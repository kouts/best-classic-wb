"""Verify the updater's versioned ZIP and installer hardfile integration."""

from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import distribution
import package
import updater_payload as updater
from update_inventory import verify_ledger


class UpdaterPayloadTests(unittest.TestCase):
    def test_bad_release_versions_fail_before_invoking_make(self):
        for version in ("", "1.2", "1.2.3-beta", "1.02.3", "1.2.3\n2.0.0"):
            with self.subTest(version=version), self.assertRaises(ValueError):
                updater.build_payload(version, None)

    def build_test_payload(self):
        def compiler(command, check):
            output = next(arg.split("=", 1)[1] for arg in command if arg.startswith("BUILD_DIR="))
            (Path(output) / "BCWBUpdate").write_bytes(updater.HUNK_HEADER)

        with TemporaryDirectory() as work, patch.object(updater.subprocess, "run", compiler):
            return updater.build_payload("4.1.20", work)

    def test_native_payload_has_a_tool_icon_and_dependency_notice(self):
        payload = self.build_test_payload()
        self.assertEqual(payload.keys(), updater.PROTECTION.keys())
        self.assertEqual(payload[updater.VERSION_FILE], b"4.1.20\n")
        self.assertIn(b"Serge A. Zaitsev", payload[updater.NOTICE])
        self.assertIn(b"Mozilla Public License", payload[updater.NOTICE])
        self.assertTrue(payload[updater.ROOTS].startswith(b"ACS1"))
        self.assertTrue(payload[updater.TLS].startswith(updater.HUNK_HEADER))
        guide = payload[updater.RECOVERY]
        self.assertIn(b"SYS:Backups/BCWBUpdate/", guide)
        self.assertIn(b"SYS:System/BCWBUpdate.state", guide)
        self.assertNotIn(b"\r", guide)
        icon = payload[updater.ICON]
        self.assertEqual(icon[:4], b"\xe3\x10\x00\x01")
        self.assertEqual(icon[48], 3)
        self.assertIn(b"ICONFACE", icon)
        self.assertEqual(icon.count(b"IMAG"), 2)

    def test_workbench_manual_has_a_multiview_icon_and_linked_topics(self):
        payload = self.build_test_payload()
        icon = payload["Locale/Help/BCWBUpdate.guide.info"]
        self.assertEqual(icon[:4], b"\xe3\x10\x00\x01")
        self.assertEqual(icon[48], 4)  # WBPROJECT
        self.assertIn(b"SYS:Utilities/MultiView\0", icon)
        guide = payload["Locale/Help/BCWBUpdate.guide"].decode("ascii")
        self.assertTrue(guide.startswith("@DATABASE BCWBUpdate.guide\n"))
        nodes = re.findall(r'^@NODE "([^"]+)"', guide, re.MULTILINE)
        self.assertEqual(nodes[:1], ["Main"])
        self.assertGreater(len(nodes), 1)
        self.assertEqual(len(nodes), len(set(nodes)))
        self.assertEqual(guide.count("@ENDNODE"), len(nodes))
        contents = guide.split("@ENDNODE", 1)[0]
        self.assertEqual(set(re.findall(r'LINK "([^"]+)"', contents)), set(nodes[1:]))
        self.assertEqual(set(re.findall(r'LINK "([^"]+)"', guide)), set(nodes))
        self.assertIn("SYS:" + updater.RECOVERY, guide)

    def test_media_and_source_ledger_agree(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "packages").mkdir()
            installer = distribution.RELEASE_ROOT + "BCWB"
            (root / installer).parent.mkdir(parents=True)
            (root / installer).write_bytes(b"; BCWB:FLAG-CHECK\n; BCWB:LEGACY-NAMES\n; BCWB:CATALOGUE-PROTECTION\n; End of script.\n")
            files = {path: path.encode("ascii") for path in updater.PROTECTION}
            files[updater.VERSION_FILE] = b"90.0.1\n"
            sentinels = {0: updater.PROGRAM, 2: updater.ICON}
            archive, media = root / "build.zip", root / "build.hdf"
            with (patch.object(distribution, "REPO", root), patch.object(package, "REPO", root),
                  patch.object(distribution, "tracked_sources", return_value={installer}),
                  patch.object(distribution, "FLAG_SENTINELS", sentinels),
                  patch.object(updater, "build_payload", return_value=files), redirect_stdout(StringIO())):
                distribution.build_from_sources(archive, version="90.0.1")
                distribution.build_hdf_from_sources(media, version="90.0.1")
            ledger = json.loads(archive.with_suffix(".sources.json").read_text())
            self.assertEqual(ledger["version"], "90.0.1")
            verify_ledger(ledger, archive)
            label, disk = distribution.disk_inventory(media)
            self.assertEqual(label, "BCWBInstall")
            with distribution.open_shipment(archive) as shipment:
                self.assertNotIn(distribution.PAYLOAD + updater.VERSION_FILE, shipment.namelist())
                self.assertIn(b'RENAME "SYS:S/BCWB-Version.install" "SYS:S/BCWB-Version"\n\n; End of script.',
                              shipment.read(installer))
                for path, data in files.items():
                    member = distribution.PAYLOAD + updater.media_path(path)
                    self.assertEqual(shipment.read(member), data)
                    self.assertEqual(ledger["files"][member]["kind"], "updater")
                    self.assertEqual(disk[member[4:]]["sha256"], package.digest(data))
                    self.assertEqual(disk[member[4:]]["protection"], updater.PROTECTION[path])
