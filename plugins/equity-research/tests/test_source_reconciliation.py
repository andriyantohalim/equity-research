import sys,unittest
from copy import deepcopy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from source_reconciliation import compare
from research import read
class ReconciliationTests(unittest.TestCase):
    def test_values_and_missing_periods(self):
        d=read(ROOT/"examples/synthetic.json");c=deepcopy(d)
        self.assertEqual(compare(d,c)["status"],"consistent")
        c["financials"][0]["revenue"]+=10
        c["prices"].pop()
        r=compare(d,c)
        self.assertEqual(r["status"],"mismatch")
        self.assertTrue(any(x["field"]=="revenue" for x in r["differences"]))
        self.assertTrue(any(x["reason"]=="missing_candidate" for x in r["differences"]))
    def test_incompatible_and_tolerance(self):
        d=read(ROOT/"examples/synthetic.json");c=deepcopy(d);c["security"]["ticker"]="OTHER"
        with self.assertRaises(ValueError):compare(d,c)
        with self.assertRaises(ValueError):compare(d,d,relative_tolerance=float("nan"))
