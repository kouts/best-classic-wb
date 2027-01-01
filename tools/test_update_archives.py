"""Cross-check generated archives against independent installed file maps."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from update_archives import build_pack, build_update, check_reader_capacity, plan_update, verify_archive
from update_fixtures import ADDITION, APPLICATION, SETTINGS, HOOK, INTERRUPT, fixture, generate
from update_lha import LhaReader
from update_writer import write_lha
from updater_payload import HUNK_HEADER, PROGRAM


def contents(path):
    with LhaReader(path) as reader:
        return {name: b"".join(reader.chunks()) for name, _ in reader.members()}


class UpdateArchiveTests(unittest.TestCase):
    def test_native_manifest_limits_include_containers_and_keys(self):
        # Object, key, array and one token per array element.
        document = {"entries": [0] * (65536 - 3)}
        check_reader_capacity(document, 1024 * 1024)
        with self.assertRaisesRegex(ValueError, "1 MiB"):
            check_reader_capacity(document, 1024 * 1024 + 1)
        document["entries"].append(0)
        with self.assertRaisesRegex(ValueError, "token"):
            check_reader_capacity(document, 1024 * 1024)

    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name) / "fixture"
        cls.pack = generate(cls.root, retry=True)

    def test_interruption_fixture_changes_only_second_hook_and_notes(self):
        repeat = verify_archive(self.root / "AC-retry.lha")
        self.assertEqual(self.pack["steps"][0], repeat["steps"][0])
        first = verify_archive(self.root / "BC.lha")
        retry = verify_archive(self.root / "BC-retry.lha")
        self.assertEqual(first["operations"], retry["operations"])
        self.assertEqual(contents(self.root / "BC-retry.lha")["PostInstall"], INTERRUPT)

    def test_exact_transitions_and_backup_count(self):
        operations = []
        for source, target in ("AB", "BC"):
            archive = self.root / f"{source}{target}.lha"
            document = verify_archive(archive)
            members = contents(archive)
            old, before = fixture(source)
            new, after = fixture(target)
            self.assertEqual((document["from"], document["to"]), (old["version"], new["version"]))
            observed = {item["path"]: item for item in old["entries"]}
            for op in document["operations"]:
                path = op["path"]
                operations.append(path)
                if op["action"] == "remove":
                    self.assertFalse(any(key.startswith(path + "/") for key in before))
                    if "after_drawer" in op:
                        self.assertNotIn(op["after_drawer"], before)
                    del before[path], observed[path]
                else:
                    self.assertEqual(path in before, op["action"] == "replace")
                    before[path] = members["Files/" + path] if op["type"] == "file" else None
                    observed[path] = {k: v for k, v in op.items() if k != "action"}
            self.assertEqual(observed, {item["path"]: item for item in new["entries"]})
            self.assertEqual(before, after)
        self.assertEqual(operations.count(APPLICATION), 2)
        self.assertEqual((len(operations), len(set(operations))), (9, 8))
        members = contents(self.root / "AB.lha")
        self.assertEqual(members["Files/" + SETTINGS], fixture("A")[1][SETTINGS])
        self.assertEqual(members["PreInstall"], HOOK)

    def test_pack_reuses_exact_archives_and_rejects_gaps(self):
        pack = self.root / "AC.lha"
        self.assertEqual(verify_archive(pack), self.pack)
        data = contents(pack)
        first, second = self.root / "AB.lha", self.root / "BC.lha"
        for step, original in zip(self.pack["steps"], (first, second), strict=True):
            self.assertEqual(data[step["path"]], original.read_bytes())
        rebuilt = self.root / "again.lha"
        build_pack([first, second], rebuilt, number=1, notes=self.pack["notes"])
        self.assertEqual(pack.read_bytes(), rebuilt.read_bytes())
        with self.assertRaises(ValueError):
            build_pack([second, first], self.root / "gap.lha", number=2)
        self.assertFalse((self.root / "gap.lha").exists())

    def test_repacked_wrong_bytes_fail_even_with_valid_lha_crc(self):
        for index, name in enumerate(("Files/" + ADDITION, "PreInstall")):
            stage = self.root / f"bad{index}"
            archive = stage.with_suffix(".lha")
            members = contents(self.root / "AB.lha")
            members[name] = bytes([members[name][0] ^ 1]) + members[name][1:]
            for path, data in members.items():
                target = stage / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
            write_lha(stage, archive, members)
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                verify_archive(archive)

    def test_bad_source_cannot_produce_an_archive(self):
        output = self.root / "wrong.lha"
        with self.assertRaises((ValueError, FileNotFoundError)):
            build_update(fixture("A")[0], fixture("B")[0], self.root / "A", output)
        self.assertFalse(output.exists())

    def test_updater_marker_uses_the_installed_path(self):
        old, new = fixture("A")[0], fixture("B")[0]
        self.assertFalse(plan_update(old, new)["updater"])
        for document in (old, new):
            app = next(item for item in document["entries"] if item["path"] == APPLICATION)
            app["path"] = "System/BCWBUpdate"
            app["protection"] = 0
        self.assertTrue(plan_update(old, new)["updater"])
        for mask in (2, 8, 64):
            app["protection"] = mask
            with self.assertRaisesRegex(ValueError, "executable"):
                plan_update(old, new)

    def test_self_replacement_uses_original_second_archive(self):
        root = self.root / "replacement"
        builds = [self.root / name for name in ("before", "after")]
        for build in builds:
            build.write_bytes(HUNK_HEADER + build.name.encode("ascii"))
        with self.assertRaisesRegex(ValueError, "distinct"):
            generate(root, updaters=builds[:1] * 2)
        pack = generate(root, updaters=builds)
        self.assertEqual(verify_archive(root / "AC.lha"), pack)
        self.assertEqual([step["updater"] for step in pack["steps"]], [True, False])
        self.assertEqual(contents(root / "AB.lha")["Files/" + PROGRAM], HUNK_HEADER + b"after")
        self.assertEqual((root / "BC.lha").read_bytes(), (self.root / "BC.lha").read_bytes())

    def test_self_replacement_requires_native_executable_header(self):
        with self.assertRaisesRegex(ValueError, "Hunk"):
            generate(self.root / "invalid", updaters=(self.root / "A.json", self.root / "B.json"))
        self.assertFalse((self.root / "invalid/AB.lha").exists())

    def test_updater_cannot_disappear_or_become_a_drawer(self):
        source = fixture("A")[0]
        app = next(item for item in source["entries"] if item["path"] == APPLICATION)
        source["entries"] = [app | {"path": "System/BCWBUpdate"}]
        drawer = {"path": "System/BCWBUpdate", "type": "directory", "comment": "", "protection": 0}
        for entries in ([], [drawer]):
            with self.assertRaisesRegex(ValueError, "replacement"):
                plan_update(source, source | {"version": "90.0.1", "entries": entries})
        with self.assertRaisesRegex(ValueError, "replacement"):
            plan_update(fixture("A")[0], source | {"version": "90.0.1", "entries": [drawer]})

    def test_case_only_move_is_a_removal_then_an_addition(self):
        source = fixture("A")[0]
        app = next(item for item in source["entries"] if item["path"] == APPLICATION)
        source["entries"] = [app]
        renamed = APPLICATION.lower()
        target = source | {"version": "90.0.1", "entries": [app | {"path": renamed}]}
        changes = plan_update(source, target)["operations"]
        self.assertEqual([(op["action"], op["path"]) for op in changes],
                         [("remove", APPLICATION), ("add", renamed)])
