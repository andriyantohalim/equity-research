import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from acquisition_plan import research_plan
from test_data_provider import provider

class AcquisitionPlanTests(unittest.TestCase):
    security=dict(issuer="Synthetic",ticker="X",exchange="TEST",currency="USD")
    def test_shared_targets_and_deduplication(self):
        result=research_plan(self.security,"2025-01-01",[provider("prices")],datasets=["prices","financials","prices"])
        self.assertEqual([x["dataset"] for x in result["datasets"]],["identity","prices","financials"])
        self.assertEqual(result["datasets"][1]["target"]["sessions"],252)
        self.assertEqual(result["datasets"][2]["target"]["standalone_quarters"],8)
        self.assertFalse(result["executed"])
    def test_permission_and_scope(self):
        result=research_plan(self.security,"2025-01-01",[provider("no",authorized=False)],datasets=["prices"])
        self.assertEqual(result["datasets"][1]["candidate_ids"],[])
        with self.assertRaises(ValueError):
            research_plan(self.security,"2025-01-01",[],datasets=["portfolio"])
