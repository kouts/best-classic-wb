"""Local release candidate gates exercised with real ZIPs, hardfiles and LHAs."""

from contextlib import ExitStack, redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path, PurePosixPath
from shutil import copyfile
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import distribution as dist
from package import ADFSVolume, BlkDevFactory, FSString, REPO, digest, metadata
from release_gate import sha256, verify_release
from update_archives import build_update, json_bytes, verify_archive
import update_inventory
from update_release import CATALOGUE, INVENTORY, RECEIPT, main
from updater_payload import HUNK_HEADER, PROGRAM, PROTECTION, TLS_DIR, VERSION_FILE, media_path


BASE, NEXT, FRESH = "90.0.0", "90.0.1", "90.0.2"
TOOL, RETIRED, SCRIPT = "Tools/Pilot", "Tools/Retired", "Rexxc/BCWB-UpdateDefIcons.rexx"
DEFICONS = update_inventory.DEFICONS
ORIGINAL_ICONS, INSTALLED_ICONS = b"fixture OS prefs", b"fixture BCWB prefs"
DRAWER = {"type": "directory", "protection": 0, "comment": ""}
RECEIPT_FIELDS = {"schema", "version", "kind", "previous", "zipSha256", "hdfSha256", "inventorySha256",
                  "catalogueSha256", "previousInventorySha256", "previousCatalogueSha256", "updateSha256",
                  "evidenceSha256"}


def attributes(path, data, protection=2, comment=""):
    return {"path": path, "type": "file", "protection": protection, "comment": comment,
            "bytes": len(data), "sha256": digest(data)}


def hardfile(path, files, drawers=(), *, label="OS3.2"):
    parents = set(drawers)
    for name in (*files, *drawers):
        parents.update(str(parent) for parent in PurePosixPath(name).parents if parent.parts)
    device = BlkDevFactory().create(str(path), force=False, options={"chs": "64,1,32"})
    try:
        volume = ADFSVolume(device)
        volume.create(FSString(label), is_ffs=True, is_longname=True)
        nodes = {".": volume.get_root_dir()}
        for name in sorted(parents, key=lambda value: (value.count("/"), value)):
            item = PurePosixPath(name)
            nodes[name] = nodes[str(item.parent)].create_dir(FSString(item.name))
        for name, (data, protection, comment) in files.items():
            item = PurePosixPath(name)
            nodes[str(item.parent)].create_file(FSString(item.name), data, metadata({
                "protection": protection, "comment": comment,
            })).flush()
        volume.close()
    finally:
        device.close()


class ReleaseCandidateTests(unittest.TestCase):
    def setUp(self):
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        (REPO / "tmp").mkdir(exist_ok=True)
        self.root = Path(self.stack.enter_context(TemporaryDirectory(prefix="sol-m7-test-", dir=REPO / "tmp")))
        self.stack.enter_context(redirect_stdout(StringIO()))
        catalogue = self.root / "packages"
        catalogue.mkdir()
        (catalogue / "fixture.json").touch()
        self.stack.enter_context(patch.multiple(dist, REPO=self.root, RELEASE_HELP={}, OS_ORIGINS={},
                                                DELETED_DESCRIPTORS=(), EXECUTE_TARGETS=()))
        self.stack.enter_context(patch.multiple(update_inventory, DEFICONS_ORIGINAL=digest(ORIGINAL_ICONS),
                                                DEFICONS_INSTALLED=digest(INSTALLED_ICONS)))
        self.package = self.stack.enter_context(patch.object(dist, "load_package"))
        self.clean = self.root / "clean.hdf"
        self.drawers = ("Tools", "Rexxc", "Libs", "S", "System", "Locale/Help")
        hardfile(self.clean, {DEFICONS: (ORIGINAL_ICONS, 2, "OS prefs")}, self.drawers)
        self.media_evidence = self.root / "media-review.md"
        self.media_evidence.write_text("Fixture cold boot and launch reviewed.\n", encoding="utf-8")

    def json_file(self, name, document):
        path = self.root / name
        path.write_bytes(json_bytes(document))
        return path

    def media(self, version, *, zip_version=None, hdf_version=None, installed_version=None):
        folder = self.root / version
        folder.mkdir()
        candidate, diff = folder / "candidate", folder / "diff.json"
        zip_path, hdf_path = folder / "product.zip", folder / "installer.hdf"
        reference = folder / "expected.hdf"
        zip_installed, hdf_installed = folder / "zip-installed.hdf", folder / "hdf-installed.hdf"
        zip_report, hdf_report = folder / "zip.json", folder / "hdf.json"
        ledger = folder / "sources.json"
        packages = {TOOL: (b"program-" + version.encode(), 0, "first" if version == BASE else "reviewed"),
                    SCRIPT: (b"prefs script", 2, "")}
        if version == BASE:
            packages[RETIRED] = (b"retired", 2, "")
        self.package.return_value = {"files": [attributes(name, *value) for name, value in packages.items()],
                                     "directories": [{"path": "Tools", **DRAWER}]}
        generated = {name: (HUNK_HEADER + b"fixture" if name == PROGRAM else b"generated", protection, "")
                     for name, protection in PROTECTION.items()}
        payload = packages | generated
        payload[VERSION_FILE] = ((version + "\n").encode("ascii"), 2, "")
        installed = payload | {DEFICONS: (INSTALLED_ICONS, 2, "OS prefs")}
        if installed_version:
            installed[VERSION_FILE] = ((installed_version + "\n").encode("ascii"), 2, "")
        hardfile(reference, installed, (*self.drawers, TLS_DIR))
        copyfile(reference, zip_installed)
        copyfile(reference, hdf_installed)

        zip_payload = payload.copy()
        if zip_version:
            zip_payload[VERSION_FILE] = ((zip_version + "\n").encode("ascii"), 2, "")
        entries = {}
        with ZipFile(zip_path, "w") as archive:
            archive.writestr(dist.PAYLOAD + TLS_DIR + "/", b"")
            for name, (data, _, _) in zip_payload.items():
                member = dist.PAYLOAD + media_path(name)
                archive.writestr(member, data)
                entries[member] = {"kind": "updater" if name in PROTECTION else "package", "sha256": digest(data),
                                   "installedPath": name, "package": "fixture", "source": "private/source"}
        ledger.write_bytes(json_bytes({"version": version, "development": True, "files": entries,
                                       "directories": [dist.PAYLOAD + TLS_DIR + "/"]}))
        if hdf_version:
            payload[VERSION_FILE] = ((hdf_version + "\n").encode("ascii"), 2, "")
        hardfile(hdf_path, {(dist.PAYLOAD + media_path(name)).removeprefix("src/"): item for name, item in payload.items()},
                 label="BCWBInstall")
        verify_release(zip_path, zip_path, reference, zip_installed, self.media_evidence, zip_report)
        verify_release(hdf_path, hdf_path, reference, hdf_installed, self.media_evidence, hdf_report, asset="HDF")
        options = {"version": version, "zip": zip_path, "zip-report": zip_report, "hdf": hdf_path,
                   "hdf-report": hdf_report, "clean": self.clean, "installed": zip_installed,
                   "ledger": ledger, "candidate": candidate, "diff": diff}
        return options, installed

    def run_cmd(self, action, options, *switches):
        main([action, *switches, *(item for key, value in options.items() for item in ("--" + key, str(value)))])

    def rejected(self, action, options, message, *switches):
        with redirect_stderr(StringIO()) as stderr, self.assertRaises(SystemExit) as result:
            self.run_cmd(action, options, *switches)
        self.assertEqual(result.exception.code, 1)
        self.assertIn(message, stderr.getvalue())
        self.assertFalse((options["candidate"] / RECEIPT).exists())

    def read(self, path):
        return json.loads(path.read_bytes())

    def receipt(self, options, kind, *, previous=None, archive=None):
        candidate = options["candidate"]
        self.assertEqual({path.name for path in candidate.iterdir()},
                         {INVENTORY, CATALOGUE, RECEIPT} | ({archive.name} if archive else set()))
        doc = self.read(candidate / RECEIPT)
        self.assertEqual(doc.keys(), RECEIPT_FIELDS)
        self.assertEqual(doc["schema"], 1)
        self.assertEqual((doc["kind"], doc["version"], doc["previous"]), (kind, options["version"], previous))
        for key in ("zip", "hdf"):
            self.assertEqual(doc[key + "Sha256"], sha256(options[key]))
        self.assertEqual(doc["inventorySha256"], sha256(candidate / INVENTORY))
        self.assertEqual(doc["catalogueSha256"], sha256(candidate / CATALOGUE))
        for key in ("previousInventory", "previousCatalogue"):
            path = options.get("previous-inventory" if key.endswith("Inventory") else "previous-catalogue")
            self.assertEqual(doc[key + "Sha256"], sha256(path) if path else None)
        self.assertEqual(doc["updateSha256"], sha256(archive) if archive else None)
        self.assertRegex(doc["evidenceSha256"], r"^[0-9a-f]{64}$")
        for path in candidate.glob("*.json"):
            self.assertNotIn(b"private", path.read_bytes())
            self.assertNotIn(str(self.root).encode(), path.read_bytes())

    def previous(self, candidate, *, update_controls=False):
        inventory, catalogue = candidate / INVENTORY, candidate / CATALOGUE
        if update_controls:
            live = self.read(catalogue) | {"enabled": False, "message": "Review pending", "packNumber": 7}
            catalogue = self.json_file("live-catalogue.json", live)
        return {"previous-inventory": inventory, "previous-inventory-sha256": sha256(inventory),
                "previous-catalogue": catalogue, "previous-catalogue-sha256": sha256(catalogue)}

    def test_baseline_and_fresh_have_no_incoming_archive(self):
        base, _ = self.media(BASE)
        self.rejected("build", base | {"version": "2.4.0"}, "Release version must advance", "--baseline")
        self.run_cmd("build", base, "--baseline")
        self.assertFalse((base["candidate"] / RECEIPT).exists())
        self.run_cmd("verify", base, "--baseline")
        self.receipt(base, "baseline")
        catalogue = self.read(base["candidate"] / CATALOGUE)
        self.assertEqual((catalogue["baseline"], catalogue["latest"], catalogue["enabled"], catalogue["steps"]),
                         (BASE, BASE, True, []))

        later, _ = self.media(FRESH)
        later |= self.previous(base["candidate"], update_controls=True)
        self.run_cmd("build", later, "--fresh")
        extra = later["candidate"] / "Update-90.0.0-to-90.0.2.lha"
        extra.write_bytes(b"not allowed")
        self.rejected("verify", later, "exactly the expected release files", "--fresh")
        extra.unlink()
        report_path = later["hdf-report"]
        report_data = report_path.read_bytes()
        report_path.write_bytes(report_data + b"\n")
        self.rejected("verify", later, "differ from the private build diff", "--fresh")
        report_path.write_bytes(report_data)
        self.run_cmd("verify", later, "--fresh")
        self.receipt(later, "fresh", previous=BASE)
        catalogue = self.read(later["candidate"] / CATALOGUE)
        self.assertEqual((catalogue["enabled"], catalogue["message"], catalogue["packNumber"]),
                         (False, "Review pending", 7))
        self.assertEqual(catalogue["steps"], [{"from": BASE, "to": FRESH, "fresh": True, "notes": ""}])
        stale = later | self.previous(later["candidate"]) | {
            "version": "90.0.3", "candidate": self.root / "skip-boundary", "diff": self.root / "skip.json",
            "previous-inventory": base["candidate"] / INVENTORY,
            "previous-inventory-sha256": sha256(base["candidate"] / INVENTORY),
        }
        self.rejected("build", stale, "must match the catalogue's latest release")

    def test_rejects_stale_media_reports_and_wrong_version_files(self):
        for field, version, message in (("zip_version", BASE, "ZIP installer version"),
                                        ("hdf_version", NEXT, "HDF installer version"),
                                        ("installed_version", FRESH, "Verified installed disk version")):
            with self.subTest(field=field):
                later = {BASE: NEXT, NEXT: FRESH, FRESH: "90.0.3"}[version]
                options, _ = self.media(version, **{field: later})
                self.rejected("build", options, message, "--baseline")
                self.assertFalse(options["candidate"].exists())

        options, _ = self.media("90.0.4")
        hdf_report = self.read(options["hdf-report"])
        options["hdf-report"].write_bytes(json_bytes(hdf_report | {"referenceSha256": "0" * 64}))
        self.rejected("build", options, "same verified installation reference", "--baseline")
        options["hdf-report"].write_bytes(json_bytes(hdf_report | {"status": "mismatch"}))
        self.rejected("build", options, "passing HDF release report", "--baseline")
        options["hdf-report"].write_bytes(json_bytes(hdf_report))
        with options["hdf"].open("ab") as stream:
            stream.write(b"untested changes")
        self.rejected("build", options, "differs from its passing release report", "--baseline")

    def test_ordinary_update_checks_archive_and_both_installed_outcomes(self):
        base, _ = self.media(BASE)
        self.run_cmd("build", base, "--baseline")
        options, installed = self.media(NEXT)
        options |= self.previous(base["candidate"])
        self.rejected("build", options | {"previous-inventory-sha256": "0" * 64}, "differs from its SHA-256 pin")
        self.rejected("build", options | {"diff": options["candidate"] / "diff.json"}, "outside the candidate")
        hook = self.root / "post-install"
        hook.write_bytes(b"; fixture repeatable hook\n")
        notes = self.root / "notes.md"
        notes.write_text("## Updated — reviewed\n", encoding="utf-8")
        self.run_cmd("build", options | {"notes": notes, "post-install": hook})
        candidate = options["candidate"]
        archive = candidate / f"Update-{BASE}-to-{NEXT}.lha"
        manifest = verify_archive(archive, required_kind="update")
        self.assertEqual(manifest["notes"], "Updated — reviewed")
        self.assertEqual(manifest["hooks"][0]["sha256"], sha256(hook))
        self.assertEqual([(op["action"], op["path"]) for op in manifest["operations"]],
                         [("remove", RETIRED), ("replace", TOOL)])
        self.rejected("verify", options, "requires both closed upgrade disks")

        clean, custom = self.root / "clean-upgraded.hdf", self.root / "custom-upgraded.hdf"
        custom_files = installed | {"Tools/Private": (b"preserved", 2, "local")}
        hardfile(clean, installed, (*self.drawers, TLS_DIR))
        hardfile(custom, custom_files, (*self.drawers, TLS_DIR))
        expected = self.read(candidate / INVENTORY)
        expected["entries"].extend([attributes("Tools/Private", *custom_files["Tools/Private"]),
                                    {"path": RETIRED, "type": "absent"}])
        custom_expected = self.json_file("local-expected.json", expected)
        common = {"schema": 1, "updateSha256": sha256(archive), "notes": "Private fixture evidence"}
        clean_review = common | {"installedSha256": sha256(clean), "expectedSha256": sha256(candidate / INVENTORY),
                                 "checks": {"coldBoot": True, "affectedSoftware": True}}
        custom_checks = dict.fromkeys(("coldBoot", "preservation", "backup", "retry", "hooksRepeat"), True)
        custom_review = common | {"installedSha256": sha256(custom), "expectedSha256": sha256(custom_expected),
                                  "checks": custom_checks}
        clean_evidence = self.json_file("clean-review.json", clean_review)
        custom_evidence = self.json_file("custom-review.json", custom_review)
        options |= {"clean-upgraded": clean, "custom-upgraded": custom, "custom-expected": custom_expected,
                    "clean-evidence": clean_evidence, "custom-evidence": custom_evidence}

        original_archive = archive.read_bytes()
        archive.write_bytes(original_archive[:20])
        self.rejected("verify", options, archive.name)
        archive.write_bytes(original_archive)

        altered = self.read(candidate / INVENTORY)
        for entry in altered["entries"]:
            if entry["path"] == TOOL:
                entry["comment"] = "wrong reviewed metadata"
        repacked = self.root / "wrong-operations.lha"
        build_update(self.read(options["previous-inventory"]), altered, options["zip"], repacked,
                     notes=manifest["notes"], post_install=hook)
        copyfile(repacked, archive)
        self.rejected("verify", options, "differs from the planned release operations")
        archive.write_bytes(original_archive)

        catalogue_path = candidate / CATALOGUE
        original_catalogue = catalogue_path.read_bytes()
        catalogue_path.write_bytes(json_bytes(self.read(catalogue_path) | {"message": "not the reviewed history"}))
        self.rejected("verify", options, "differs from the planned release history")
        catalogue_path.write_bytes(original_catalogue)

        for change, message in (({"notes": " \n"}, "nonempty runtime evidence"),
                                ({"checks": custom_checks | {"hooksRepeat": False}}, "failed or missing check"),
                                ({"checks": {"coldBoot": True}}, "failed or missing check"),
                                ({"installedSha256": "0" * 64}, "differs from the exact update"),
                                ({"expectedSha256": "0" * 64}, "differs from the exact update"),
                                ({"updateSha256": "0" * 64}, "differs from the exact update")):
            with self.subTest(change=change):
                custom_evidence.write_bytes(json_bytes(custom_review | change))
                self.rejected("verify", options, message)
        custom_evidence.write_bytes(json_bytes(custom_review))

        incomplete = expected | {"entries": [item for item in expected["entries"] if item["path"] != RETIRED]}
        custom_expected.write_bytes(json_bytes(incomplete))
        self.rejected("verify", options, "omit managed paths")
        custom_expected.write_bytes(json_bytes(expected))

        wrong = self.root / "bad-clean-upgrade.hdf"
        hardfile(wrong, installed | {TOOL: (installed[TOOL][0], 2, "wrong")}, (*self.drawers, TLS_DIR))
        self.rejected("verify", options | {"clean-upgraded": wrong}, "Clean upgrade differs from reviewed expectations")
        wrong_custom = self.root / "bad-custom-upgrade.hdf"
        hardfile(wrong_custom, installed, (*self.drawers, TLS_DIR))
        self.rejected("verify", options | {"custom-upgraded": wrong_custom}, "Customized upgrade differs")

        self.run_cmd("verify", options)
        self.receipt(options, "update", previous=BASE, archive=archive)

        fresh, _ = self.media(FRESH)
        fresh |= self.previous(candidate, update_controls=True)
        self.run_cmd("build", fresh, "--fresh")
        self.run_cmd("verify", fresh, "--fresh")
        self.receipt(fresh, "fresh", previous=NEXT)
        catalogue = self.read(fresh["candidate"] / CATALOGUE)
        self.assertEqual(catalogue["steps"], [self.read(candidate / CATALOGUE)["steps"][0],
                                             {"from": NEXT, "to": FRESH, "fresh": True, "notes": ""}])


if __name__ == "__main__":
    unittest.main()
