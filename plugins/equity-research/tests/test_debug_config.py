import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class DebugSkillTests(unittest.TestCase):
    def test_shared_policy_and_privacy(self):
        for name in ("equity-research-debug","equity-research-feedback"):
            text=(ROOT/"skills"/name/"SKILL.md").read_text()
            self.assertIn("name: "+name,text)
            self.assertIn("NO_RATING",text)
            self.assertIn("debug-qa.md",text)
