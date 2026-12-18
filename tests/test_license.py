"""MIT licence text, its packaged copy, manifest declaration and release allowlist."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from package_public import PREFIX, allowed

MIT_MARKERS = (
    "MIT License",
    "Copyright (c) 2026 Andriyanto Halim",
    "Permission is hereby granted, free of charge",
    'THE SOFTWARE IS PROVIDED "AS IS"',
)


class LicenseTests(unittest.TestCase):
    def test_repository_and_packaged_licence_are_identical_mit_text(self):
        root = ROOT / "LICENSE"
        packaged = ROOT / "plugins" / "equity-research" / "LICENSE"
        self.assertTrue(root.is_file())
        self.assertEqual(root.read_bytes(), packaged.read_bytes(), "packaged copy must match the root licence")
        text = root.read_text(encoding="utf-8")
        for marker in MIT_MARKERS:
            self.assertIn(marker, text)

    def test_manifest_declares_the_licence(self):
        manifest = json.loads((ROOT / "plugins" / "equity-research" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["license"], "MIT")

    def test_staged_archive_allowlist_ships_the_licence(self):
        self.assertTrue(allowed(PREFIX + "LICENSE"))


if __name__ == "__main__":
    unittest.main()
