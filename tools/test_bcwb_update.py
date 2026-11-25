import argparse
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import apply_update
import bcwb
import update_report


class DiscoveryTests(unittest.TestCase):
    def test_one_source_failure_still_reports_entire_catalogue(self):
        def fetch(url):
            if "github.com" in url:
                raise OSError("source temporarily unavailable")
            return b"Version: 999.0\n\nrelease notes"

        output = io.StringIO()
        relevant = {"igame", "benchtrash", "newmeter", "render", "bcwb-startup"}
        catalog = {key: value for key, value in update_report.catalogue().items() if key in relevant}
        with patch.object(update_report, "catalogue", return_value=catalog), \
                patch.object(update_report, "content", side_effect=fetch) as content, redirect_stdout(output):
            status = bcwb.check_updates(argparse.Namespace(packages=[], package=[], json=True))
        report = json.loads(output.getvalue())
        self.assertEqual(status, 1)
        self.assertEqual(set(report), set(catalog))
        self.assertEqual(report["igame"]["status"], "check_failed")
        self.assertEqual(report["benchtrash"]["status"], "newer_release")
        self.assertEqual(report["newmeter"]["status"], "newer_release")
        self.assertEqual(report["render"]["status"], "manual_review")
        self.assertEqual(report["bcwb-startup"]["status"], "unconfigured")
        self.assertEqual(content.call_count, 3)


class ArchiveLinkDiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.package = {"version": "18.9", "updates": {
            "type": "archive_link", "url": "https://whdload.de/whdload/",
            "assetPattern": r"WHDLoad_(?P<version>[0-9]+(?:\.[0-9]+)+)_usr\.lzx",
        }}

    def test_selects_unique_user_archive_for_discovery(self):
        listing = b"""
          <a href="WHDLoad_20.1_dev.lzx">developer</a>
          <a href="WHDLoad_usr.lha">unversioned</a>
          <a href="WHDLoad_20.1_usr.lzx">user</a>
          <a href="WHDLoad_20.1_usr.lzx">duplicate link</a>
          <a href="https://other.invalid/WHDLoad_99.1_usr.lzx">external</a>
        """
        with patch.object(update_report, "content", return_value=listing) as fetch:
            result = update_report.discover_update(self.package, None)
        fetch.assert_called_once_with("https://whdload.de/whdload/")
        self.assertEqual(result["status"], "newer_release")
        self.assertEqual(result["observedVersion"], "20.1")
        self.assertEqual(result["candidate"]["url"], "https://whdload.de/whdload/WHDLoad_20.1_usr.lzx")

    def test_leaves_multiple_match_or_missing_listing_for_review(self):
        for listing, expected in (
            (b'<a href="WHDLoad_20.1_usr.lzx">a</a><a href="WHDLoad_20.2_usr.lzx">b</a>',
             "candidate_asset_ambiguous"),
            (b'<a href="WHDLoad_usr.lha">unversioned</a>', "version_unverified"),
        ):
            with self.subTest(expected=expected), patch.object(update_report, "content", return_value=listing):
                result = update_report.discover_update(self.package, None)
            self.assertEqual(result["status"], expected)
            self.assertNotIn("candidate", result)


    def test_requires_named_version_capture(self):
        self.package["updates"]["assetPattern"] = r"WHDLoad_[0-9.]+_usr\.lzx"
        with patch.object(update_report, "content") as fetch:
            result = bcwb.discover(self.package)
        fetch.assert_not_called()
        self.assertEqual(result["status"], "check_failed")
        self.assertIn("named version group", result["detail"])


class PreparationTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.package = {
            "version": "1.0", "archives": {"old.zip": {"url": "old", "sha256": "old", "extractor": "7zip"}},
            "files": [
                {"path": "Libs/demo.library", "source": "Libs/demo.library", "archive": "old.zip",
                 "protection": 2, "comment": "Original comment", "sha256": "old"},
                {"path": "Libs/demo.info", "source": "src/demo.info", "sha256": "keep"},
            ],
        }
        stream = io.BytesIO()
        with ZipFile(stream, "w") as archive:
            archive.writestr("Libs/demo.library", b"new executable")
        self.data = stream.getvalue()
        self.asset = {"filename": "new.zip", "url": "asset", "publisherDigest": "sha256:" + update_report.checksum(self.data)}

    def test_preserves_local_files_and_reuses_exact_member(self):
        with patch.object(update_report, "content", return_value=self.data):
            candidate = bcwb.automatic_manifest(self.package, "1.1", self.asset, self.root / "archives", self.root)
        self.assertEqual(candidate["version"], "1.1")
        self.assertEqual(candidate["files"][1], self.package["files"][1])
        self.assertEqual(candidate["files"][0], self.package["files"][0] | {
            "archive": "new.zip", "sha256": update_report.checksum(b"new executable"),
        })
        self.assertEqual(self.package["files"][0]["archive"], "old.zip")

    def test_publisher_digest_mismatch_stops_before_extraction(self):
        self.asset["publisherDigest"] = "sha256:" + "0" * 64
        with patch.object(update_report, "content", return_value=self.data), self.assertRaisesRegex(
            ValueError, "Publisher digest mismatch"
        ):
            bcwb.automatic_manifest(self.package, "1.1", self.asset, self.root / "archives", self.root)
        self.assertFalse((self.root / "archives").exists())

    def test_missing_and_ambiguous_mappings_stop_before_extraction(self):
        for listed, expected in (([], "Missing exact"),
                                 (["Libs/demo.library", "libs/demo.library"], "Ambiguous")):
            with self.subTest(listed=listed), patch.object(update_report, "content", return_value=self.data), \
                    patch.object(bcwb, "archive_members", return_value=listed), \
                    patch.object(bcwb, "extract_archive") as extract, self.assertRaisesRegex(ValueError, expected):
                bcwb.automatic_manifest(self.package, "1.1", self.asset, self.root / "archives", self.root)
            extract.assert_not_called()


class EvidenceTests(unittest.TestCase):
    def test_requires_a_version_for_multiple_proposals(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            for version in ("1.80", "1.81"):
                path = root / "benchtrash" / version
                path.mkdir(parents=True)
                (path / "run.json").touch()
            with self.assertRaisesRegex(ValueError, "benchtrash@1.80, benchtrash@1.81"):
                bcwb.find_run(argparse.Namespace(package="benchtrash", run=None), {"runs": root})
            selected = bcwb.find_run(argparse.Namespace(package="benchtrash@1.80", run=None), {"runs": root})
            self.assertEqual(selected, root / "benchtrash/1.80")

    def test_edited_runtime_evidence_blocks_application(self):
        with TemporaryDirectory() as temp:
            run = Path(temp)
            installed, runtime = run / "installed.hdf", run / "runtime.md"
            installed.write_bytes(b"disk")
            runtime.write_bytes(b"original notes")
            report = {"stockImage": {"sha256": "base", "volume": "OS3.2"}}
            record = {"proposalSha256": "proposal"}
            bcwb.write_json(run / "verification.json", report | {
                "status": "matched", **record,
                "installed": str(installed), "installedSha256": bcwb.sha256(installed),
                "runtime": str(runtime), "runtimeSha256": bcwb.sha256(runtime),
            })
            runtime.write_bytes(b"edited notes")
            with patch.object(bcwb, "reviewed_run", return_value=(run, record, {}, report, {}, {})), \
                    patch.object(bcwb, "promote") as promote, self.assertRaisesRegex(ValueError, "stale"):
                bcwb.apply_update(argparse.Namespace(), {})
            promote.assert_not_called()


class PromotionTests(unittest.TestCase):
    def test_build_failure_preserves_current_checkout(self):
        with TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            repo, run = root / "repo", root / "run"
            repo.mkdir()
            run.mkdir()

            def git(*args, repo=repo, **kwargs):
                return git_original(*args, repo=repo, **kwargs)

            git_original = apply_update.git
            git("init", "-b", "main")
            (repo / "tracked").write_bytes(b"untouched")
            git("add", "tracked")
            git("-c", "user.name=Test", "-c", "user.email=fixture@example.invalid",
                "-c", "core.hooksPath=" + str(root / "absent-hooks"), "commit", "-m", "fixture")
            head = git("rev-parse", "HEAD").stdout.decode().strip()

            with patch.object(apply_update, "git", side_effect=git), \
                    patch.object(apply_update, "build_patch", side_effect=subprocess.CalledProcessError(1, "build")), \
                    self.assertRaises(subprocess.CalledProcessError):
                apply_update.promote("fixture", {"version": "1.1"}, {}, run, None, None, "update/fixture",
                                     "fixture", head, {})
            self.assertEqual(git("symbolic-ref", "--short", "HEAD").stdout.strip(), b"main")
            self.assertEqual(git("status", "--porcelain").stdout, b"")
            self.assertEqual(git("branch", "--list", "update/fixture").stdout, b"")
            self.assertEqual((repo / "tracked").read_bytes(), b"untouched")
            self.assertFalse((run / "build").exists())
            self.assertEqual(git("worktree", "list", "--porcelain").stdout.count(b"worktree "), 1)

    def test_development_zip_rejects_an_extra_change(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            baseline, candidate = root / "before.zip", root / "after.zip"
            for path, first, second in ((baseline, b"old", b"keep"), (candidate, b"new", b"unexpected")):
                with ZipFile(path, "w") as archive:
                    archive.writestr("first", first)
                    archive.writestr("second", second)
            with self.assertRaisesRegex(ValueError, "second"):
                apply_update.verify_zip_delta(baseline, candidate, {"first": update_report.checksum(b"new")})


if __name__ == "__main__":
    unittest.main()
