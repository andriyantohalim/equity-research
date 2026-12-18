import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research_quality_gate import quality
from research import read
class QualityTests(unittest.TestCase):
    def setUp(self):
        self.d=read(ROOT/"examples/synthetic.json")
    def test_scope_specific_coverage(self):
        self.assertEqual(quality(self.d,{"features":["fundamentals"]})["status"],"partial")
        self.assertEqual(quality(self.d,{"features":["technical"]})["status"],"blocked")
        self.assertEqual(quality(self.d,{"features":["balanced_thesis"]})["status"],"blocked")
    def test_real_snapshot_without_evidence_blocked(self):
        self.d["synthetic"]=False
        self.assertEqual(quality(self.d,{"features":["fundamentals"]})["status"],"blocked")
    def test_wrong_numeric_claim_blocks(self):
        claim=dict(dataset="fundamentals",period=self.d["financials"][0]["period_end"],metric="fcf",value=999,source_id="fixture",absolute_tolerance=0)
        evidence=dict(claims=[claim],listing_type="common_share",listing=None,primary=None)
        self.assertEqual(quality(self.d,{"features":["fundamentals"]},evidence)["status"],"blocked")
    def test_depositary_receipt_cannot_omit_basis(self):
        evidence=dict(claims=[],listing_type="depositary_receipt",listing=None,primary=None)
        self.assertEqual(quality(self.d,{"features":["fundamentals"]},evidence)["status"],"blocked")
