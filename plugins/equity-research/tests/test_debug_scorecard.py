import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from debug_config import configure
from debug_scorecard import score
class ScoreTests(unittest.TestCase):
    def test_missing_is_not_pass(self):
        c=configure("both","copilot","report",fmt="pdf")
        result=score(c,[{"check":"policy","status":"pass"},{"check":"installation","status":"pass"}])
        self.assertEqual(result["coverage_pct"],25)
        self.assertEqual(result["observed_score_pct"],100)
        self.assertEqual(result["status"],"incomplete")
        self.assertEqual(result["independent_review"],"not_established")
    def test_failed_check_not_hidden(self):
        c=configure("feedback","codex","session",["fundamentals"])
        result=score(c,[{"check":"session_binding","status":"fail"}])
        self.assertEqual(result["status"],"fail")
        self.assertEqual(result["observed_score_pct"],0)
