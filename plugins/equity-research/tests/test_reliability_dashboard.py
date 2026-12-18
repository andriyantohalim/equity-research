import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from evaluate import suite,prepare
from reliability_dashboard import build
class DashboardTests(unittest.TestCase):
    def test_all_skills_and_blocked_count(self):
        s=suite();runs=[prepare(s,"codex","model","fixture") for _ in range(3)]
        result=build(s,runs)
        self.assertEqual(len(result["skills"]),50)
        self.assertEqual(sum(x["counts"]["blocked"] for x in result["skills"]),131)
        self.assertEqual(result["status"],"blocked")
        self.assertEqual(result["usage_status"],"not_measured")
