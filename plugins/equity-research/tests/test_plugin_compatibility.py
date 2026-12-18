import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"scripts"))
from plugin_compatibility import check

class CompatibilityTests(unittest.TestCase):
    def test_real_manifest(self):
        self.assertIn("equity-research-orchestrator", check(ROOT)["skills"])
    def test_bad_onboarding_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)/"plugin"
            shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns("__pycache__", ".venv", "output"))
            path = root/".codex-plugin/plugin.json"
            data = json.loads(path.read_text(encoding="utf-8"))
            for target in ("../SKILL.md", "./skills/missing/SKILL.md"):
                data["onboardingSkill"] = target
                path.write_text(json.dumps(data), encoding="utf-8")
                with self.assertRaises(ValueError):
                    check(root)
