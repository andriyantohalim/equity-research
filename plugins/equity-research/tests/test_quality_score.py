import unittest
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from quality_score import quality_score,GROUPS
from guardrail_engine import load_policy

class QualityTests(unittest.TestCase):
    def test_complete_and_blocked(self):
        checks=[{"id":x,"status":"pass"} for ids in GROUPS.values() for x in ids]
        self.assertEqual(quality_score({"checks":checks},load_policy())["score"],100)
        checks[-1]["status"]="blocked"
        quality=quality_score({"checks":checks},load_policy())
        self.assertLess(quality["score"],100)
        self.assertFalse(quality["may_override_blocker"])
    def test_missing_checks(self):
        self.assertEqual(quality_score({"checks":[]},load_policy())["score"],0)
