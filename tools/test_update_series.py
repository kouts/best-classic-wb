import unittest

from update_series import pack_plan, plain_notes


class SeriesTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = {
            "baseline": "1.0.0", "latest": "3.0.1", "packNumber": 7,
            "steps": [
                {"from": "1.0.0", "to": "1.1.0", "fresh": False, "updater": True, "notes": "Updater"},
                {"from": "1.1.0", "to": "3.0.0", "fresh": False, "updater": False, "notes": "Major"},
                {"from": "3.0.0", "to": "3.0.1", "fresh": False, "updater": False, "notes": "Bug fix"},
            ],
        }

    def test_only_fresh_install_resets_the_range(self):
        name, number, steps, notes = pack_plan(self.catalogue)
        self.assertEqual(name, "BCWB-SP8-1.0.0-to-3.0.1.lha")
        self.assertEqual(number, 8)
        self.assertEqual(steps, self.catalogue["steps"])
        self.assertIn("1.0.0 through 3.0.1", notes)
        self.catalogue["steps"][1]["fresh"] = True
        name, number, steps, notes = pack_plan(self.catalogue)
        self.assertEqual(name, "BCWB-SP8-3.0.0-to-3.0.1.lha")
        self.assertEqual(steps, self.catalogue["steps"][2:])
        self.assertNotIn("Updater", notes)

    def test_missing_release_and_empty_range_block_packs(self):
        for steps in ([], self.catalogue["steps"][1:], self.catalogue["steps"][:-1]):
            with self.assertRaises(ValueError):
                pack_plan(self.catalogue | {"steps": steps})
        self.catalogue["steps"][-1]["fresh"] = True
        with self.assertRaises(ValueError):
            pack_plan(self.catalogue)

    def test_semantic_release_plain_notes(self):
        text = ("### Features\n\n\n* Open **Update** ([abc1234](https://example.org/commit/abc1234))\n"
                "* Fix [#12](https://example.org/issues/12) in `SYS:System`\n")
        self.assertEqual(plain_notes(text), "Features\n\n- Open Update\n- Fix #12 in SYS:System")
