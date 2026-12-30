from contextlib import redirect_stdout
from io import BytesIO, StringIO
import json
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile, ZipInfo

import distribution
import fix_installed_names
import package


class DistributionLayoutTests(unittest.TestCase):
    def test_build_templates_new_drawers_and_both_types_of_replacement(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "packages").mkdir()
            stock_path = root / "stock.zip"
            output = root / "release.zip"
            payload = distribution.PAYLOAD
            installer_path = distribution.RELEASE_ROOT + "BCWB"
            installer = (b'; BCWB:FLAG-CHECK\nCOPY "BCWB_Files" TO SYS: ALL BUF 10\n; BCWB:LEGACY-NAMES\n'
                         b'; BCWB:CATALOGUE-PROTECTION\nEcho Done\n')
            with ZipFile(stock_path, "w") as archive:
                archive.writestr(installer_path, installer)
                archive.writestr(payload + "Tools/", b"")
                donor = ZipInfo(payload + "Tools/Template/")
                donor.external_attr = 0x41ED0010
                archive.writestr(donor, b"")
                archive.writestr(payload + "Tools/Before", b"old file")
                archive.writestr(payload + "Tools/ToFile/", b"")

            file_paths = ["Tools/Before/Nested/marker", "Tools/ToFile"]
            for name in [installer_path, *(payload + path for path in file_paths)]:
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(installer if name == installer_path else b"fixture")
            package_data = {
                "baseline": distribution.BASELINE, "archives": {},
                "developmentZipRemovals": ["Tools/Before", "Tools/ToFile"],
                "directories": [{
                    "path": path, "developmentZipTemplate": "Tools/Template",
                    "protection": 4, "comment": "Review drawer",
                } for path in ("Tools/Before", "Tools/Before/Nested", "Tools/Before/Empty")],
                "files": [{
                    "path": path, "source": payload + path, "developmentZipTemplate": "Tools/Before",
                    "protection": 2, "comment": "Review file", "sha256": package.digest(b"fixture"),
                } for path in file_paths],
            }
            (root / "packages/test.json").write_text(json.dumps(package_data), encoding="utf-8")
            checkout_files = {installer_path, *(payload + path for path in file_paths)}
            with (
                patch.object(distribution, "REPO", root), patch.object(package, "REPO", root),
                patch.object(distribution, "STOCK_SHA256", package.digest(stock_path.read_bytes())),
                patch.object(distribution, "tracked_sources", return_value=checkout_files),
                patch.object(distribution, "FLAG_SENTINELS", {2: "Tools/ToFile"}),
                redirect_stdout(StringIO()),
            ):
                distribution.build(stock_path, root, output, development=True)

            with ZipFile(output) as release:
                self.assertNotIn(payload + "Tools/Before", release.namelist())
                self.assertNotIn(payload + "Tools/ToFile/", release.namelist())
                self.assertEqual(release.read(payload + "Tools/ToFile"), b"fixture")
                self.assertTrue(release.getinfo(payload + "Tools/Before/Empty/").is_dir())
                self.assertEqual(release.getinfo(payload + "Tools/Before/").external_attr, donor.external_attr)
                self.assertIn(b'FileNote "SYS:Tools/Before" "Review drawer"', release.read(installer_path))
            ledger = json.loads(output.with_suffix(".sources.json").read_text(encoding="utf-8"))
            self.assertEqual(ledger["directoryAdditions"][payload + "Tools/Before/"]["package"], "test")
            self.assertIn(payload + "Tools/Before/Empty/", ledger["files"][installer_path]["metadataEntries"])

    def test_missing_parent_drawer_rejects_build_layout(self):
        drawer = {"path": "Tools/Missing/New", "developmentZipTemplate": "Tools/Template",
                  "protection": 0, "comment": ""}
        with self.assertRaisesRegex(ValueError, "No declared parent drawer"):
            distribution.directory_additions(
                {"test": {"directories": [drawer]}}, {distribution.PAYLOAD + "Tools/Template/"}, {},
            )


# The files the installer protected with hand-written PROTECT lines.
HAND_PROTECTED = (
    "C/AmigaKeyRemapper", "C/CardPatch", "C/CardReset", "C/DMS", "C/DoMIME", "C/FBlit", "C/FBlitGUI",
    "C/FPPrefs", "C/FText", "C/Gui", "C/Gui4Cli", "C/HackProPack", "C/LZX", "C/LhA", "C/OpenDrawer",
    "C/OpenURL", "C/PPLoadSeg020", "C/ProcessIcon", "C/SetVNC", "C/TitleShadow", "C/TransADF", "C/UnADF",
    "C/UnARJ", "C/UnTAR", "C/WBRun", "C/WHDLoad", "C/WHDLoadCD32", "C/Zip", "C/arc", "C/exe2arc", "C/fixiff",
    "C/gzip", "C/rawread", "C/tar", "C/unrar", "C/unzip", "C/xad2lha", "C/xadLibInfo", "C/xadList",
    "C/xadUnDisk", "C/xadUnFile", "C/xadUnFileM", "C/xadUnTar", "C/xfdDecrunch", "C/xfdDecrunchAddr",
    "C/xfdLibInfo", "C/xfdList", "C/xfdPatch", "C/xfdScan", "C/xfdUnlink", "C/zoo",
    "Expansion/Copper-Demon/Enable/WBStartup/Copper", "Internet/MiamiDx/MiamiDx", "Prefs/ABackup",
    "Prefs/MagicMenuPrefs", "Prefs/OpenURL", "Prefs/SimpleFindPrefs", "Programs/ABackup/ABackup",
    "Programs/Amiga Explorer/AExplorer", "Programs/DOpus/DirectoryOpus", "Programs/DOpus/c/DOpusRT",
    "Programs/DeliTracker2/DeliTracker", "Programs/Eagleplayer/Eagleplayer", "Programs/FileX/FileX",
    "Programs/JanoEditor/JanoEditor", "Programs/JanoEditor/JanoPrefs", "Programs/SimpleFind/SimpleFind",
    "Programs/SuperDuper/SetTDDelay", "Programs/TSgui/TSgui", "Programs/VirusZ/VirusZ",
    "Programs/Avalanche/Avalanche", "Programs/GameRunWB/GameRunWB", "System/ViewFonts", "Tools/CharMap",
    "Tools/Commodities/NewMode", "Tools/Commodities/PM", "Tools/Commodities/PowerSnap",
    "Tools/Commodities/ToolAlias", "Tools/CopyIcon", "Tools/SCSIMounter", "Tools/snoopdos", "Utilities/DTView2",
    "WBStartup/ClickNot", "WBStartup/Copper-Demon",
)


class ZipEncodingTests(unittest.TestCase):
    def test_encodes_each_protection_class_for_amiga_unzip(self):
        expected = {0x00: (3, 0o100755 << 16), 0x02: (3, 0o100644 << 16)}
        expected.update({mask: (1, mask << 16) for mask in (0x01, 0x08, 0x20, 0x22, 0x40, 0x42, 0x80)})

        self.assertEqual({mask: distribution.zip_encoding(mask) for mask in expected}, expected)

    def test_lists_masks_the_zip_cannot_carry(self):
        files = [{"path": "C/Tool", "protection": 0x20}, {"path": "C/Odd", "protection": 0x0F}]

        self.assertEqual(distribution.zip_encoding(0x0F), (3, 0o100644 << 16))
        self.assertEqual(distribution.unencodable_files(files), files[1:])

    def test_layout_comparison_accepts_only_the_catalogue_encoding(self):
        member, installer = distribution.PAYLOAD + "C/Tool", distribution.RELEASE_ROOT + "BCWB"
        encodings = distribution.payload_encodings([member, installer], [{"path": "C/Tool", "protection": 0x20}])
        with TemporaryDirectory() as folder:
            def shipment(name, attributes):
                path = Path(folder) / name
                with ZipFile(path, "w") as archive:
                    for filename in (member, installer):
                        entry = ZipInfo(filename)
                        entry.create_system, entry.external_attr = attributes.get(filename, (3, 0o100644 << 16))
                        archive.writestr(entry, b"content")
                return path

            stock = shipment("stock.zip", {})
            encoded = shipment("encoded.zip", {member: (1, 0x20 << 16)})

            self.assertEqual(distribution.compare_zip(stock, encoded, encodings=encodings), 2)
            for number, attributes in enumerate(({}, {member: (1, 0x40 << 16)},
                                                 {member: (1, 0x20 << 16), installer: (1, 0x20 << 16)})):
                with self.subTest(attributes=attributes), self.assertRaisesRegex(ValueError, "attributes differ"):
                    distribution.compare_zip(stock, shipment(f"{number}.zip", attributes), encodings=encodings)


class NameEncodingTests(unittest.TestCase):
    MEMBER = distribution.PAYLOAD + "Catalogs/fran\u00e7ais/x"

    def shipment(self, entry_type):
        stream = BytesIO()
        with ZipFile(stream, "w") as archive:
            entry = entry_type(self.MEMBER)
            entry.flag_bits = distribution.ZIP_UTF8
            archive.writestr(entry, b"content")
        return stream

    def test_writes_latin_1_names_without_the_utf_8_flag(self):
        # Pins the private ZipInfo method that AmigaZipInfo overrides.
        stream = self.shipment(distribution.AmigaZipInfo)
        raw = self.MEMBER.encode("latin-1")

        self.assertEqual(stream.getvalue().count(raw), 2)  # Local header and central directory.
        with distribution.open_shipment(stream) as archive:
            (entry,) = archive.infolist()
            self.assertEqual((entry.filename, entry.flag_bits & distribution.ZIP_UTF8), (self.MEMBER, 0))
            self.assertEqual(archive.read(entry), b"content")

    def test_rejects_a_name_amiga_unzip_would_shorten(self):
        with self.assertRaisesRegex(ValueError, "drops bytes"):
            distribution.AmigaZipInfo("a\x85b")._encodeFilenameFlags()

    def test_development_keeps_spellings_and_stock_keeps_the_2_1_12_names(self):
        for installed_name, expected in ((distribution.amiga_name, "catalogs/fran\u00e7ais/x"),
                                         (distribution.guest_name, "catalogs/fran\u00e3\u00a7ais/x")):
            with self.subTest(installed_name=installed_name.__name__):
                self.assertEqual(distribution.payload_members([self.MEMBER], installed_name),
                                 {expected: self.MEMBER})

    def test_layout_comparison_requires_amiga_names_in_development_builds(self):
        with TemporaryDirectory() as folder:
            stock, amiga = Path(folder) / "stock.zip", Path(folder) / "amiga.zip"
            stock.write_bytes(self.shipment(ZipInfo).getvalue())
            amiga.write_bytes(self.shipment(distribution.AmigaZipInfo).getvalue())

            self.assertEqual(distribution.compare_zip(stock, amiga, amiga_names=True), 1)
            with self.assertRaisesRegex(ValueError, "attributes differ"):
                distribution.compare_zip(stock, stock, amiga_names=True)


# Every language of AmigaOS 3.2, as Locale/Languages names it.
OS_LANGUAGES = (
    "czech", "dansk", "deutsch", "english_british", "espa\u00f1ol", "fran\u00e7ais", "greek", "italiano",
    "nederlands", "norsk", "polski", "portugu\u00eas", "russian", "srpski", "svenska", "t\u00fcrk\u00e7e",
)


class InstalledNameTests(unittest.TestCase):
    def test_language_drawers_are_spelled_as_amigados_matches_them(self):
        # AmigaDOS ignores case, and some archives capitalise their drawers.
        spellings = {name.casefold(): language for language in OS_LANGUAGES
                     for name in (language, distribution.guest_name(language))}
        drawers = distribution.catalogue_drawers(distribution.catalogue_manifests())
        paths = [PurePosixPath(entry["path"]) for entry in drawers]

        self.assertEqual([
            str(path) for path in paths
            if path.parent.name.casefold() == "catalogs"
            and spellings.get(path.name.casefold(), path.name).casefold() != path.name.casefold()
        ], [])

    def test_catalogue_has_no_name_left_to_migrate(self):
        names = fix_installed_names.garbled_names(distribution.tracked_sources())

        for manifest in sorted((package.REPO / "packages").glob("*.json")):
            with self.subTest(package=manifest.stem):
                self.assertEqual(fix_installed_names.rename_paths(manifest.read_text(encoding="utf-8"), names)[1], 0)

    def test_migration_renames_only_old_installed_paths_and_keeps_the_formatting(self):
        names = fix_installed_names.garbled_names([distribution.PAYLOAD + "Docs/Espa\u00f1ol/a.txt", "src/x"])
        manifest = ('{"updates": {"memberSources": {"Docs/Espa\u00c3\u00b1ol/a.txt": {}}},\n'
                    ' "files": [{"path": "Docs/Espa\u00c3\u00b1ol/a.txt",  "source": "Espa\u00f1ol/a.txt"}],\n'
                    ' "directories": [{"path":"Docs/Espa\u00c3\u00b1ol"}]}\n')

        renamed, count = fix_installed_names.rename_paths(manifest, names)

        self.assertEqual(count, 3)
        self.assertEqual(renamed, manifest.replace("\u00c3\u00b1", "\u00f1"))


class CatalogueProtectionTests(unittest.TestCase):
    ANCHORED = b"Before\n; BCWB:FLAG-CHECK\nCOPY\n; BCWB:LEGACY-NAMES\n; BCWB:CATALOGUE-PROTECTION\nAfter\n"

    def generate(self, *entries, drawers=()):
        files = [{"path": path, "protection": mask, "comment": comment} for path, mask, comment in entries]
        content, counts = distribution.add_catalogue_protection(self.ANCHORED, files, drawers)
        return content.decode("latin-1").splitlines(), counts

    def test_checks_sentinels_before_the_copy_and_repairs_every_file_and_drawer_after_it(self):
        lines, counts = self.generate(
            ("C/FBlit", 0, ""), ("Devs/Data[1] (x)", 0, ""), ("C/WBRun", 0x20, 'Say "hi"'), ("C/None", 15, ""),
            drawers=[{"path": "Devs", "protection": 0}],
        )

        self.assertEqual(lines, [
            "Before",
            "; Generated: flag check",
            "Set BCWBRepairFlags 0",
            'Set BCWBFlags `List BCWB_Files/C/FBlit LFORMAT "%A"`',
            'IF NOT "$BCWBFlags" EQ "----rwed"',
            "  Set BCWBRepairFlags 1",
            "ENDIF",
            'Set BCWBFlags `List BCWB_Files/C/WBRun LFORMAT "%A"`',
            'IF NOT "$BCWBFlags" EQ "--p-rwed"',
            "  Set BCWBRepairFlags 1",
            "ENDIF",
            'IF "$BCWBRepairFlags" EQ "1"',
            '  ECHO "Files were not unpacked with UnZip; flags will be repaired after copying."',
            "ENDIF",
            "Unset BCWBFlags",
            "; Generated: end of flag check",
            "COPY",
            "; Generated: old names",
            "; Generated: end of old names",
            "; Generated: flags and comments",
            'Protect "SYS:C/None" FLAGS d',
            'Protect "SYS:C/None" FLAGS -d',
            'FileNote "SYS:C/WBRun" "Say *"hi*""',
            'IF "$BCWBRepairFlags" EQ "1"',
            "  Resident C:Protect PURE",
            '  Protect "SYS:C/FBlit" FLAGS rwed',
            '  Protect "SYS:C/None" FLAGS d',
            '  Protect "SYS:C/None" FLAGS -d',
            '  Protect "SYS:C/WBRun" FLAGS prwed',
            '  Protect "SYS:Devs" FLAGS rwed',
            "  Protect \"SYS:Devs/Data'[1'] '(x')\" FLAGS rwed",
            "  Resident Protect REMOVE",
            "ENDIF",
            "Unset BCWBRepairFlags",
            "; Generated: end of flags and comments",
            "After",
        ])
        self.assertEqual(counts, {"legacy": 0, "check": 13, "always": 3, "repair": 8})

    def test_removes_old_files_then_empty_old_drawers_deepest_first(self):
        files = [{"path": path} for path in ("Docs/Espa\u00f1ol/a", "Docs/Espa\u00f1ol.info", "C/LhA")]
        drawers = [{"path": path} for path in ("Docs", "Docs/Espa\u00f1ol", "Docs/Espa\u00f1ol/b")]
        old = "SYS:Docs/Espa\u00c3\u00b1ol"

        self.assertEqual(distribution.legacy_script(files, drawers), [
            "FAILAT 21",
            *(line for path in (old + ".info", old + "/a", old + "/b", old)
              for line in (f'IF EXISTS "{path}"', f'  Delete "{path}" QUIET', "ENDIF")),
            "FAILAT 10",
        ])

    def test_rejects_an_old_name_that_reads_as_a_pattern(self):
        with self.assertRaisesRegex(ValueError, "Unsafe old path"):
            distribution.legacy_script([{"path": "Docs/Espa\u00f1ol (x)"}], [])

    def test_release_installer_removes_every_old_name_without_all(self):
        manifests = distribution.catalogue_manifests()
        files, drawers = distribution.catalogue_files(manifests), distribution.catalogue_drawers(manifests)
        expected = {distribution.guest_name(entry["path"]) for entry in [*files, *drawers]
                    if not entry["path"].isascii()}

        deletes = [line.strip() for line in distribution.legacy_script(files, drawers) if "Delete" in line]

        self.assertEqual({line.split('"')[1].removeprefix("SYS:") for line in deletes}, expected)
        self.assertEqual({line.rsplit('"', 1)[1] for line in deletes}, {" QUIET"})

    def test_release_catalogue_has_every_sentinel_and_no_unencodable_file(self):
        files = distribution.catalogue_files(distribution.catalogue_manifests())

        self.assertEqual(distribution.flag_sentinels(files), distribution.FLAG_SENTINELS)
        self.assertEqual(distribution.unencodable_files(files), [])

    def test_drawers_include_parents_that_no_manifest_declares(self):
        declared = {"path": "Classes/DataTypes", "protection": 0}
        manifests = [{"directories": [declared], "files": [{"path": "Classes/DataTypes/x", "protection": 2}]}]

        self.assertEqual(distribution.catalogue_drawers(manifests),
                         [declared, {"path": "Classes", "protection": 0}])

    def test_rejects_a_sentinel_with_another_protection(self):
        with self.assertRaisesRegex(ValueError, "sentinel"):
            self.generate(("C/FBlit", 2, ""), ("C/Tool", 0, ""))

    def test_formerly_hand_protected_files_stay_runnable(self):
        files = distribution.catalogue_files(distribution.catalogue_manifests())
        masks = {entry["path"]: entry["protection"] for entry in files}

        self.assertEqual([path for path in HAND_PROTECTED if masks[path] & 0x02], [])
        self.assertEqual(masks["C/xadUnF"], 0x40)

    def test_requires_exactly_one_of_each_anchor(self):
        for content in (b"Echo\n", b"; BCWB:FLAG-CHECK\n", self.ANCHORED + b"; BCWB:CATALOGUE-PROTECTION\n"):
            with self.subTest(content=content), self.assertRaisesRegex(ValueError, "anchor"):
                distribution.add_catalogue_protection(content, [], [])

    def test_installer_has_no_hand_written_protection(self):
        installer = (package.REPO / distribution.RELEASE_ROOT / "BCWB").read_text(encoding="latin-1")
        commands = [line for line in installer.splitlines() if line.strip().lower().startswith("protect ")]

        self.assertEqual(commands, [])


if __name__ == "__main__":
    unittest.main()

class SourceBuildTests(unittest.TestCase):
    def test_aux_checkout_alias_keeps_the_literal_uae_file_separate(self):
        prefix = distribution.PAYLOAD + "Storage/DOSDrivers/"
        alias, member, escaped = (prefix + name for name in ("AUX_.info", "AUX.info", "__uae___AUX_info"))
        with patch.object(distribution, "tracked_sources", return_value={alias, escaped}):
            self.assertEqual(distribution.shipment_sources(), {member: alias, escaped: escaped})
        with patch.object(distribution, "tracked_sources", return_value={alias, member}):
            with self.assertRaisesRegex(ValueError, "Duplicate checkout paths"):
                distribution.shipment_sources()

    def test_build_uses_manifest_flags_and_checked_out_case_without_reference_zip(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "packages").mkdir()
            payload_path = distribution.PAYLOAD + "Tools/Foo"
            installer_path = distribution.RELEASE_ROOT + "BCWB"
            installer = (b'; BCWB:FLAG-CHECK\nCOPY "BCWB_Files" TO SYS: ALL BUF 10\n'
                         b'; BCWB:LEGACY-NAMES\n; BCWB:CATALOGUE-PROTECTION\n')
            for path, content in ((payload_path, b"tool"), (installer_path, installer)):
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content)
            data = {"baseline": distribution.BASELINE, "archives": {},
                    "directories": [{"path": "Tools/Empty", "protection": 0, "comment": ""}],
                    "files": [{"path": "Tools/foo", "source": "unused", "protection": 0,
                               "comment": "", "sha256": package.digest(b"tool")}]}
            (root / "packages/test.json").write_text(json.dumps(data))
            output = root / "out.zip"
            with (patch.object(distribution, "REPO", root), patch.object(package, "REPO", root),
                  patch.object(distribution, "tracked_sources", return_value={payload_path, installer_path}),
                  patch.object(distribution, "FLAG_SENTINELS", {0: "Tools/foo"}),
                  redirect_stdout(StringIO())):
                distribution.build_from_sources(output)
                with ZipFile(output, metadata_encoding="latin-1") as archive:
                    self.assertEqual(archive.read(payload_path), b"tool")
                    self.assertIn(distribution.PAYLOAD + "Tools/Empty/", archive.namelist())
                    self.assertEqual((archive.getinfo(payload_path).create_system,
                                      archive.getinfo(payload_path).external_attr), distribution.zip_encoding(0))
                    self.assertIn(b'MakeDir "SYS:Tools/Empty"', archive.read(installer_path))
                ledger = json.loads(output.with_suffix('.sources.json').read_text())
                self.assertEqual(ledger['files'][payload_path]['package'], 'test')
                second = root / "second.zip"
                distribution.build_from_sources(second)
                self.assertEqual(output.read_bytes(), second.read_bytes())
                (root / payload_path).write_bytes(b"corrupt")
                with self.assertRaisesRegex(ValueError, "checksum mismatch"):
                    distribution.build_from_sources(root / "bad.zip")
