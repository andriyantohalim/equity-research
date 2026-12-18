import json
import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from plugin_compatibility import check

class ManifestOnboardingTests(unittest.TestCase):
    def test_effective_setup_skill(self):
        result = check(ROOT)
        self.assertEqual(result["onboarding_skill"], "./skills/equity-research-setup/SKILL.md")
        self.assertIn("equity-research-setup", result["skills"])
        self.assertNotIn("com.openai", json.loads((ROOT/"plugin.json").read_text())["extensions"] if "extensions" in json.loads((ROOT/"plugin.json").read_text()) else {})
