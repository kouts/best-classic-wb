from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from amitools.fs.ADFSVolume import ADFSVolume
from amitools.fs.blkdev.BlkDevFactory import BlkDevFactory
from amitools.fs.FSString import FSString
from amitools.fs.MetaInfo import MetaInfo

import amiga_metadata
import package


HUNK = b"\x00\x00\x03\xf3program"
TEXT = b"plain text"


def entry(path, content=TEXT, *, archive="outer.lha", **fields):
    result = {
        "path": path, "source": path, "sha256": package.digest(content),
        "protection": 2, "comment": "", **fields,
    }
    if archive:
        result["archive"] = archive
    return result


class Catalogue:
    """Manifests over fake archives: listings are canned and extraction writes the given members."""

    def __init__(self, test):
        folder = TemporaryDirectory()
        test.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.members = {}
        self.listings = {}

        def extract(source, directory, archive):
            for name, content in self.members[source.name].items():
                (directory / name).parent.mkdir(parents=True, exist_ok=True)
                (directory / name).write_bytes(content)
            return directory

        def lsar(command, **kwargs):
            listing = {"lsarContents": self.listings[Path(command[-1]).name]}
            return subprocess.CompletedProcess(command, 0, json.dumps(listing).encode("utf-8"), b"")

        for patcher in (
            patch.object(package, "REPO", self.root),
            patch.object(amiga_metadata, "REPO", self.root),
            patch.object(package, "extract_archive", side_effect=extract),
            patch.object(amiga_metadata.subprocess, "run", side_effect=lsar),
            patch.object(amiga_metadata.shutil, "which", return_value="lsar"),
        ):
            patcher.start()
            test.addCleanup(patcher.stop)

    def archive(self, name, members, listing):
        (self.root / name).write_bytes(b"archive")
        self.members[name] = members
        self.listings[name] = [{"XADFileName": member, **fields} for member, fields in listing.items()]

    def data(self, files, nested=None):
        return {
            "archives": {"outer.lha": {"sha256": "outer"}}, "nestedArchives": nested or {},
            "files": files, "directories": [],
        }

    def decide(self, files, nested=None):
        decisions = amiga_metadata.decide(self.data(files, nested), self.root)
        return {decision.path: decision for decision in decisions}


class ListingTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = Catalogue(self)

    def test_reads_amiga_bits_and_amiga_lha_attributes(self):
        self.catalogue.archive("outer.lha", {}, {
            "C/Bits": {"XADAmigaProtectionBits": 0x12, "XADComment": "Note"},
            "C/LhaOS": {"LHAOS": 65, "XADDOSFileAttributes": 0x20},
            "C/Unix": {"XADPosixPermissions": 0o100755},
            "C/Dos": {"LHAOS": 77, "XADDOSFileAttributes": 0x20},
            "C/Drawer": {"XADIsDirectory": 1},
        })

        flags = amiga_metadata.archive_flags(self.catalogue.root / "outer.lha")

        self.assertEqual(flags, {
            "c/bits": {"mask": 0x12, "comment": "Note", "origin": "amiga"},
            "c/lhaos": {"mask": 0x20, "comment": None, "origin": "amiga-lha-os"},
            "c/unix": {"mask": None, "comment": None, "origin": "posix"},
            "c/dos": {"mask": None, "comment": None, "origin": "none"},
        })

    def test_missing_lsar_is_explained(self):
        with patch.object(amiga_metadata.shutil, "which", return_value=None):
            with self.assertRaisesRegex(FileNotFoundError, "lsar"):
                amiga_metadata.archive_flags(self.catalogue.root / "outer.lha")

    def test_reads_flags_and_comments_from_an_adf(self):
        adf = self.catalogue.root / "disk.adf"
        device = BlkDevFactory().create(str(adf), force=False)
        try:
            volume = ADFSVolume(device)
            volume.create(FSString("Fixture"))
            info = MetaInfo(protect=0x20, comment=FSString("Pure"))
            volume.get_root_dir().create_file(FSString("Tool"), HUNK, info).flush()
            volume.close()
        finally:
            device.close()

        self.assertEqual(amiga_metadata.adf_flags(adf), {
            "tool": {"mask": 0x20, "comment": "Pure", "origin": "amiga"},
        })


class DecisionTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = Catalogue(self)

    def test_archive_bits_win_over_content_without_the_archived_bit(self):
        self.catalogue.archive("outer.lha", {"C/Tool": HUNK}, {"c/tool": {"XADAmigaProtectionBits": 0x12}})

        decision = self.catalogue.decide([entry("C/Tool", HUNK)])["C/Tool"]

        self.assertEqual((decision.decided, decision.source), (0x02, "archive"))

    def test_content_rule_covers_missing_amiga_flags_and_local_files(self):
        members = {"Unix": HUNK, "Dos": TEXT}
        self.catalogue.archive("outer.lha", members, {
            "Unix": {"XADPosixPermissions": 0o100644}, "Dos": {"XADDOSFileAttributes": 0x20},
        })
        (self.catalogue.root / "Local").write_bytes(HUNK)

        decisions = self.catalogue.decide([
            entry("Unix", HUNK), entry("Dos"), entry("Local", HUNK, archive=None),
        ])

        self.assertEqual(
            {path: (decision.decided, decision.source) for path, decision in decisions.items()},
            {"Unix": (0, "rule"), "Dos": (2, "rule"), "Local": (0, "rule")},
        )

    def test_a_reason_keeps_the_manifest_value_and_must_not_be_empty(self):
        self.catalogue.archive("outer.lha", {"C/Tool": HUNK}, {"C/Tool": {"XADAmigaProtectionBits": 2}})
        kept = entry("C/Tool", HUNK, protection=0, comment="Mine", protectionReason="Fails without it")

        decision = self.catalogue.decide([kept])["C/Tool"]

        self.assertEqual((decision.decided, decision.comment, decision.source), (0, "Mine", "exception"))
        with self.assertRaisesRegex(ValueError, "nonempty protectionReason"):
            self.catalogue.decide([{**kept, "protectionReason": " "}])

    def test_nested_member_takes_the_flags_of_the_nested_archive(self):
        self.catalogue.archive("outer.lha", {"inner.lha": b"inner"}, {"inner.lha": {"XADAmigaProtectionBits": 2}})
        self.catalogue.archive("inner.lha", {"C/Tool": TEXT}, {"C/Tool": {"XADAmigaProtectionBits": 0x40}})
        nested = {"inner": {"archive": "outer.lha", "source": "inner.lha", "sha256": "inner"}}

        decision = self.catalogue.decide([entry("C/Tool", archive="inner")], nested)["C/Tool"]

        self.assertEqual((decision.decided, decision.source), (0x40, "archive"))

    def test_unusable_comments_are_reported_and_not_used(self):
        for comment in ("x" * 80, "two\nlines", "\u20ac"):
            with self.subTest(comment=comment):
                self.catalogue.archive("outer.lha", {"Doc": TEXT}, {
                    "Doc": {"XADAmigaProtectionBits": 2, "XADComment": comment},
                })

                decision = self.catalogue.decide([entry("Doc")])["Doc"]

                self.assertEqual(decision.comment, "")
                self.assertIn("unusable comment", decision.detail)

    def test_matches_members_that_windows_extraction_renames(self):
        self.catalogue.archive("outer.lha", {"Libs/Ace_": TEXT}, {"Libs/Ace?": {"XADAmigaProtectionBits": 0}})

        self.assertEqual(self.catalogue.decide([entry("Libs/Ace_")])["Libs/Ace_"].source, "archive")


class ApplyTests(unittest.TestCase):
    MANIFEST = """{
  "paths": ["C/Tool", "C/Fixed", "C/{not an entry}"],
  "archives": {"outer.lha": {"sha256": "outer"}},
  "directories": [],
  "files": [
    {
      "path": "C/Tool",
      "source": "C/Tool",
      "archive": "outer.lha",
      "sha256": "%(tool)s",
      "protection": 2,
      "comment": ""
    },
    {
      "path": "C/Fixed",
      "source": "C/Fixed",
      "sha256": "%(tool)s",
      "archive": "outer.lha",
      "protection": 0,
      "comment": ""
    }
  ]
}
""" % {"tool": package.digest(HUNK)}

    def setUp(self):
        self.catalogue = Catalogue(self)
        self.catalogue.archive("outer.lha", {"C/Tool": HUNK, "C/Fixed": HUNK}, {
            "C/Tool": {"XADAmigaProtectionBits": 0, "XADComment": "Tool {1}"},
            "C/Fixed": {"XADAmigaProtectionBits": 2},
        })
        (self.catalogue.root / "packages").mkdir()
        self.manifest = self.catalogue.root / "packages/fixture.json"
        self.manifest.write_text(self.MANIFEST, encoding="utf-8")

    def run_tool(self, *arguments):
        argv = ["amiga_metadata.py", *arguments, "--archives", str(self.catalogue.root)]
        with patch("sys.argv", argv), redirect_stdout(StringIO()), redirect_stderr(StringIO()) as errors:
            return amiga_metadata.main(), errors.getvalue()

    def test_apply_changes_only_the_values_and_then_check_passes(self):
        status, errors = self.run_tool("check")
        self.assertEqual(status, 1)
        self.assertIn("C/Tool", errors)

        self.assertEqual(self.run_tool("apply")[0], 0)

        self.assertEqual(self.run_tool("check")[0], 0)
        self.assertEqual(self.manifest.read_text(encoding="utf-8"), self.MANIFEST.replace(
            '''"protection": 2,
      "comment": ""''', '''"protection": 0,
      "comment": "Tool {1}"''',
        ).replace('''"protection": 0,
      "comment": ""''', '''"protection": 2,
      "comment": ""'''))

    def test_keep_runnable_records_the_reason_after_the_comment(self):
        self.assertEqual(self.run_tool("apply", "--keep-runnable")[0], 0)

        fixed = json.loads(self.manifest.read_text(encoding="utf-8"))["files"][1]
        self.assertEqual(fixed["protection"], 0)
        self.assertEqual(list(fixed)[-2:], ["comment", "protectionReason"])
        self.assertEqual(fixed["protectionReason"], amiga_metadata.KEPT_RUNNABLE)
        self.assertEqual(self.run_tool("check")[0], 0)

    def test_manifests_reject_an_empty_reason(self):
        self.manifest.write_text(
            self.MANIFEST.replace('"comment": ""', '"comment": "", "protectionReason": ""'), encoding="utf-8",
        )

        with self.assertRaisesRegex(ValueError, "protectionReason"):
            package.load_manifest(self.manifest)


class ExpectedDiskTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / "packages").mkdir()
        (self.root / "Tool").write_bytes(HUNK)
        data = {"archives": {}, "directories": [], "files": [entry("Tool", HUNK, archive=None)]}
        for target in (package, amiga_metadata):
            patcher = patch.object(target, "REPO", self.root)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.installed = self.root / "installed.hdf"
        with redirect_stdout(StringIO()):
            package.build(data, self.root, self.installed)
        data["files"][0].update(protection=0x40, comment="Note")
        (self.root / "packages/fixture.json").write_text(json.dumps(data), encoding="utf-8")

    def test_sets_the_manifest_values_on_a_copy_only(self):
        original = self.installed.read_bytes()
        output = self.root / "expected.hdf"

        amiga_metadata.expected_disk(self.installed, output)

        self.assertEqual(self.installed.read_bytes(), original)
        self.assertEqual(amiga_metadata.adf_flags(output)["tool"], {"mask": 0x40, "comment": "Note", "origin": "amiga"})
        with self.assertRaises(FileExistsError):
            amiga_metadata.expected_disk(self.installed, output)


if __name__ == "__main__":
    unittest.main()
