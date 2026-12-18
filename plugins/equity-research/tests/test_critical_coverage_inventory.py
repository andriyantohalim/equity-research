import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from coverage_gate import assess,CRITICAL,BASELINE_CRITICAL
class TrustCoverageTests(unittest.TestCase):
    def fixture(self,coverage=95,branches=90):
        return {"meta":{"branch_coverage":True},"files":{name:{"summary":{"covered_lines":coverage,"num_statements":100,"covered_branches":branches,"num_branches":100}} for name in CRITICAL}}
    def test_inventory_is_real_and_release_targets_are_expanded(self):
        self.assertTrue(set(BASELINE_CRITICAL)<set(CRITICAL))
        for name in CRITICAL:self.assertTrue((ROOT/"scripts"/name).is_file(),name)
        self.assertEqual(assess(self.fixture())["release_status"],"targets_met")
        d=self.fixture();d["files"]["runtime_bootstrap.py"]["summary"]["covered_lines"]=0
        result=assess(d)
        self.assertEqual(result["status"],"pass")
        self.assertEqual(result["release_status"],"blocked")
        self.assertIn("critical",result["release_blocked"])
        self.assertEqual(result["ci_measured"]["critical"],95)
    def test_branch_coverage_is_required_for_release(self):
        d=self.fixture();d.pop("meta")
        self.assertIn("critical_branches",assess(d)["release_blocked"])
