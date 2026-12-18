import copy,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research import read
from primary_evidence import assess
class PrimaryEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.d=read(ROOT/"examples/synthetic.json")
        self.e=dict(metric_records=[],source_inventory=[],reference=None,acquisition_id="first",reference_acquisition_id=None)
    def test_missing_evidence_is_partial(self):
        self.assertEqual(assess(self.d,self.e)["status"],"partial")
    def test_conflict_and_duplicate_acquisition(self):
        ref=copy.deepcopy(self.d)
        ref["financials"][0]["revenue"]+=1
        evidence=dict(self.e,reference=ref,reference_acquisition_id="second")
        self.assertEqual(assess(self.d,evidence)["status"],"conflicting")
        with self.assertRaises(ValueError):assess(self.d,dict(evidence,reference_acquisition_id="first"))
    def test_metric_hash_is_checked(self):
        row=self.d["financials"][0]
        self.e["metric_records"]=[dict(pointer="/financials/0/revenue",value_sha256="a"*64,source_id=row["source_id"],locator="synthetic filing line",first_public_on=row["available_on"],normalization_available_on=row["available_on"],normalization="base currency")]
        with self.assertRaises(ValueError):assess(self.d,self.e)
