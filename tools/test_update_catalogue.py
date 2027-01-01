"""Verify public catalogue history, archive binding and publication retries."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from update_archives import json_bytes
from update_catalogue import catalogue_after, read_catalogue, validate_catalogue
from update_fixtures import generate
from update_series import build_service_pack


class CatalogueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name) / "fixture"
        generate(cls.root)
        cls.baseline = catalogue_after(None, "90.0.0")

    def test_baseline_and_regular_steps(self):
        self.assertEqual(self.baseline["steps"], [])
        self.assertTrue(self.baseline["enabled"])
        self.assertEqual(self.baseline["latest"], self.baseline["baseline"])
        with self.assertRaisesRegex(ValueError, "baseline"):
            catalogue_after(None, "90.0.0", archive=self.root / "AB.lha")
        with self.assertRaisesRegex(ValueError, "required"):
            catalogue_after(self.baseline, "90.0.1")
        with self.assertRaisesRegex(ValueError, "adjacent"):
            catalogue_after(self.baseline, "90.0.2", archive=self.root / "BC.lha")
        b = catalogue_after(self.baseline, "90.0.1", archive=self.root / "AB.lha")
        c = catalogue_after(b, "90.0.2", archive=self.root / "BC.lha")
        path = self.root / "catalogue.json"
        path.write_bytes(json_bytes(c))
        self.assertEqual(read_catalogue(path), c)
        self.assertIn("Café", c["steps"][0]["notes"])
        self.assertTrue(c["steps"][1]["url"].endswith("/v90.0.2/Update-90.0.1-to-90.0.2.lha"))
        self.assertEqual(self.baseline["steps"], [])

    def test_published_steps_are_reusable_as_a_service_pack(self):
        release = self.baseline
        assets = self.root / "assets"
        assets.mkdir()
        for index, name in enumerate(("AB", "BC"), 1):
            archive = self.root / (name + ".lha")
            release = catalogue_after(release, f"90.0.{index}", archive=archive)
            asset = assets / release["steps"][-1]["url"].split("/")[-1]
            asset.write_bytes(archive.read_bytes())
        pack = build_service_pack(release, assets, assets)
        self.assertEqual(pack.name, "BCWB-SP1-90.0.0-to-90.0.2.lha")
        asset.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "Original update"):
            build_service_pack(release, assets, self.root)

    def test_suspension_survives_retry_and_fresh_install(self):
        paused = self.baseline | {"enabled": False, "message": "Please wait", "packNumber": 3}
        b = catalogue_after(paused, "90.0.1", archive=self.root / "AB.lha")
        self.assertEqual(catalogue_after(b, "90.0.1", archive=self.root / "AB.lha"), b)
        self.assertFalse(b["enabled"])
        with self.assertRaisesRegex(ValueError, "different"):
            catalogue_after(b, "90.0.1", fresh=True)
        c = catalogue_after(b, "90.0.2", fresh=True, notes="New baseline")
        self.assertNotIn("url", c["steps"][-1])
        self.assertEqual(c["packNumber"], 3)
        self.assertEqual(c["message"], paused["message"])
        self.assertFalse(c["enabled"])

    def test_malformed_catalogues_fail(self):
        b = catalogue_after(self.baseline, "90.0.1", archive=self.root / "AB.lha")
        for key, value in (("from", "1.0.0"), ("url", "http://example.org"), ("fresh", 0),
                           ("sha256", "0"), ("bytes", True), ("updater", 1), ("local", "/tmp")):
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_catalogue(b | {"steps": [b["steps"][0] | {key: value}]})
