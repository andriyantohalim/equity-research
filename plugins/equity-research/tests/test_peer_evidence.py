import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"scripts"))
from research import read
from peer_evidence import assess,DRIVERS
class PeerEvidenceTests(unittest.TestCase):
    def test_missing_is_not_coverage(self):
        d=read(ROOT/"examples/synthetic.json")
        result=assess(d,{})
        self.assertEqual(result["status"],"partial")
        self.assertEqual(result["missing_industry_drivers"],list(DRIVERS))
        with self.assertRaises(ValueError):assess(d,{"demand":{"status":"quantitative","source_ids":[],"note":"fixture"}})
