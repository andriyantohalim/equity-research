import shutil
import sys
import tempfile
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"scripts"))
from installed_identity import identify

class IdentityTests(unittest.TestCase):
    def test_actual_package_digest(self):
        first = identify(ROOT)
        self.assertEqual(first, identify(ROOT, first["content_sha256"]) | {"expected_digest_matched": False})
        self.assertEqual(first["source_revision"], "unknown")
        with self.assertRaises(ValueError):
            identify(ROOT, "0"*64)

    def test_incomplete_and_changed(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)/"copy"
            shutil.copytree(ROOT, dest, ignore=shutil.ignore_patterns("__pycache__", ".venv", "output"))
            first = identify(dest)
            path = dest/"skills/equity-research-smoke-test/SKILL.md"
            path.write_text(path.read_text(encoding="utf-8")+"\nchanged\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                identify(dest, first["content_sha256"])
            path.unlink()
            with self.assertRaises(ValueError):
                identify(dest)
