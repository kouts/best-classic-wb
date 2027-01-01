"""Checks for the public inventory and the boundary with private build evidence."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import distribution
from package import digest
import update_inventory as inventory


def file(data=b"example"):
    return {"type": "file", "protection": 2, "comment": "", "bytes": len(data), "sha256": digest(data)}


class InventoryTests(unittest.TestCase):
    def test_strict_entries_and_unique_amiga_paths(self):
        item = {"path": "Tools/Café", **file(), "protection": 52226}
        doc = {"schema": 1, "version": "10.1.0", "entries": [item]}
        self.assertEqual(inventory.validate_inventory(doc), {"tools/café": item})
        for bad in ({"schema": True}, {"version": "01.1.2"}, {"version": "10.1.0-beta.1"},
                    {"disk": "private.hdf"}, {"entries": [item, item | {"path": "tools/CAFÉ"}]},
                    {"entries": [item, item | {"path": "Tools"}]}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                inventory.validate_inventory(doc | bad)
        for bad in ({"source": "local"}, {"sha256": "0"}, {"bytes": True}, {"bytes": -1},
                    {"protection": 65536}, {"comment": "x"*80}, {"type": "directory"}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                inventory.validate_entry(item | bad)

    def test_literal_paths_and_reserved_work_areas(self):
        for path in ("", "SYS:S/Startup", "/Tools", "C//foo", "a/../b", "a/.", "a/", "a\\b",
                     "C/a\n", "☃", "x"*108, "S/BCWB-Version", "S/BCWB-Version.new",
                     "System/BCWBUpdate.state", "temp/BCWBUpdate/log", "Temp/BCWBUpdate.log",
                     "BACKUPS/bcwbupdate", "Backups/BCWBUpdate-New/A", "Backups/BCWBUpdate-Old"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                inventory.validate_path(path)
        for path in ("Temp", "System/BCWBUpdate", "System/BCWBUpdate.info", "Programs/Test (é)"):
            self.assertEqual(inventory.validate_path(path), path)

    def test_native_path_buffer_and_reserved_parents(self):
        path = ("a" * 101 + "/") * 5 + "x"
        self.assertEqual(inventory.validate_path(path), path)
        with self.assertRaises(ValueError):
            inventory.validate_path(path + "x")
        for parent in ("S", "system", "TeMp", "Backups"):
            with self.subTest(path=parent), self.assertRaises(ValueError):
                inventory.validate_entry({"path": parent, **file()})

    def test_match_ledger_to_real_zip_members(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "product.zip"
            member = distribution.PAYLOAD + "Tools/Example"
            with ZipFile(path, "w") as archive:
                archive.writestr(member, b"example")
            source = {"kind": "package", "installedPath": "Tools/Example", "sha256": digest(b"example")}
            ledger = {"development": True, "files": {member: source}, "directories": []}
            inventory.verify_ledger(ledger, path)
            for change in ({"sha256": digest(b"changed")}, {"installedPath": "Elsewhere"}, {"kind": "unknown"}):
                with self.subTest(change=change), self.assertRaises(ValueError):
                    inventory.verify_ledger(ledger | {"files": {member: source | change}}, path)

    def test_release_evidence_must_match_both_inputs(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            disk, archive, report = root / "installed", root / "zip", root / "verification.json"
            disk.write_bytes(b"disk")
            archive.write_bytes(b"zip")
            valid = {"status": "matched", "installedSha256": digest(b"disk"), "zipSha256": digest(b"zip"),
                     "differences": {"added": [], "changed": [], "removed": []}}
            for change in ({"status": "failed"}, {"installedSha256": digest(b"other")},
                           {"zipSha256": digest(b"other")}, {"differences": {}}):
                report.write_text(json.dumps(valid | change))
                with self.subTest(change=change), self.assertRaisesRegex(ValueError, "passing release"):
                    inventory.export_inventory("1.0.0", disk, disk, root / "unused", report, archive)

    def test_release_payload_requires_a_distributable_source(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            archive = root / "release.zip"
            help_path, help_member = next(iter(distribution.RELEASE_HELP.items()))
            with ZipFile(archive, "w") as shipment:
                shipment.writestr(distribution.PAYLOAD + "Tools/Test", b"program")
                shipment.writestr(help_member, b"guide")
                shipment.writestr(distribution.RELEASE_ROOT + "BCWB", b"installer")
            entries = [{"path": "Tools/Test", **file(b"program")}, {"path": help_path, **file(b"guide")}]
            inventory.release_payload(archive, entries, root / "staging")
            self.assertEqual((root / "staging/Tools/Test").read_bytes(), b"program")
            self.assertEqual((root / "staging" / help_path).read_bytes(), b"guide")
            with self.assertRaisesRegex(ValueError, "checksum"):
                inventory.release_payload(archive, [{"path": "Tools/Test", **file(b"changed")}], root / "bad")
            for path in ("C/Installer", "BCWB", inventory.DEFICONS):
                with self.subTest(path=path), self.assertRaisesRegex(ValueError, "distributable"):
                    inventory.release_payload(archive, [{"path": path, **file()}], root / "empty")

    def test_trace_distinguishes_current_and_legacy_filenames(self):
        path = "C/Café"
        member = distribution.PAYLOAD + path
        source = {"kind": "package", "package": "fixture", "sha256": digest(b"example")}
        with patch.object(distribution, "RELEASE_HELP", {}):
            for current, name in ((True, path), (False, distribution.guest_name(path))):
                ledger = {"development": current, "files": {member: source}}
                trace = distribution.trace_installed({}, {name: file()}, ledger)
                self.assertEqual(trace["installedChanges"][name], source)

    def test_only_owned_entries_exported_and_generated_bytes_reviewed(self):
        directory = {"type": "directory", "protection": 0, "comment": ""}
        script = "Rexxc/BCWB-UpdateDefIcons.rexx"
        package = {"files": [{"path": script, **file()}], "directories": [{"path": "Empty", **directory}]}
        clean = {"Private": file(), "Empty": directory,
                 inventory.DEFICONS: file() | {"sha256": inventory.DEFICONS_ORIGINAL}}
        installed = clean | {script: file(), inventory.DEFICONS: file() | {"sha256": inventory.DEFICONS_INSTALLED}}
        ledger = {"development": True, "files": {distribution.PAYLOAD + script:
                  {"kind": "package", "package": "fixture", "sha256": file()["sha256"]}}}
        with TemporaryDirectory() as temp, patch.object(distribution, "REPO", Path(temp)), \
                patch.object(distribution, "load_package", return_value=package), \
                patch.object(distribution, "RELEASE_HELP", {}), patch.object(distribution, "OS_ORIGINS", {}), \
                patch.object(distribution, "DELETED_DESCRIPTORS", ()), patch.object(distribution, "EXECUTE_TARGETS", ()):
            (Path(temp) / "packages").mkdir()
            (Path(temp) / "packages/fixture.json").touch()

            def export(entries):
                return inventory.managed_inventory("1.0.0", "OS3.2", clean, "OS3.2", entries, ledger)

            self.assertEqual({e["path"] for e in export(installed)["entries"]}, {script, "Empty", inventory.DEFICONS})
            with self.assertRaisesRegex(ValueError, "DefIcons"):
                export(installed | {inventory.DEFICONS: file(b"unexpected")})
            with self.assertRaisesRegex(ValueError, "ownership"):
                export(installed | {"Unattributed": file()})
            ledger["version"] = "1.0.0"
            ledger["directories"] = [distribution.PAYLOAD + inventory.TLS_DIR + "/"]
            installed[inventory.TLS_DIR] = directory
            for path, mask in inventory.PROTECTION.items():
                data = file(b"1.0.0\n" if path == inventory.VERSION_FILE else b"generated")
                installed[path] = data | {"protection": mask}
                ledger["files"][distribution.PAYLOAD + distribution.updater_payload.media_path(path)] = {"kind": "updater", "sha256": data["sha256"]}
            paths = {e["path"] for e in export(installed)["entries"]}
            self.assertNotIn(inventory.VERSION_FILE, paths)
            self.assertIn("System/BCWBUpdate", paths)
            self.assertIn("System/BCWBUpdate.info", paths)
            with self.assertRaisesRegex(ValueError, "installed version"):
                export(installed | {inventory.VERSION_FILE: file(b"1.0.1\n")})
            with self.assertRaisesRegex(ValueError, "Unverified updater"):
                export(installed | {"System/BCWBUpdate": file(b"other")})


if __name__ == "__main__":
    unittest.main()
