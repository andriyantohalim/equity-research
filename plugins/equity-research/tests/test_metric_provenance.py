import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"scripts"))
from research import read
from metric_provenance import check
from guardrail_engine import digest
class MetricProvenanceTests(unittest.TestCase):
    def test_missing_and_tamper(self):
        d=read(ROOT/"examples/synthetic.json");r=d["financials"][0]
        d["sources"][0]["published_on"]=r["available_on"]
        rec=dict(pointer="/financials/0/revenue",value_sha256=digest(r["revenue"]),source_id=r["source_id"],locator="synthetic table",first_public_on=r["available_on"],normalization_available_on=r["available_on"],normalization="base units")
        self.assertEqual(check(d,[])["matched"],0)
        self.assertEqual(check(d,[rec])["matched"],1)
        rec["normalization_available_on"]="2099-01-01"
        with self.assertRaises(ValueError):check(d,[rec])
