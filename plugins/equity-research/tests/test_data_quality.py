import copy,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research import read
from data_quality import inspect

class QualityTests(unittest.TestCase):
    def setUp(self):
        self.d=read(ROOT/"examples/synthetic.json")
    def test_receipt_deterministic_and_non_mutating(self):
        before=copy.deepcopy(self.d)
        r=inspect(self.d)
        self.assertEqual(r["status"],"structural_pass",r)
        self.assertEqual(r,inspect(self.d))
        self.assertEqual(self.d,before)
        rev=next(x for x in r["observations"] if x["pointer"]=="/financials/0/revenue")
        self.assertEqual(rev["currency"],"USD")
        self.assertEqual(rev["sources"][0]["id"],"fixture")
        self.assertEqual(rev["verification_status"],"structurally_checked")
    def test_invalid_source_currency_and_price_fail(self):
        for path,value in (("currency","ZZZ"),("source_id","unknown")):
            d=copy.deepcopy(self.d);d["financials"][0][path]=value
            self.assertEqual(inspect(d)["status"],"blocked")
        d=copy.deepcopy(self.d);d["prices"][0]["high"]=0
        self.assertEqual(inspect(d)["status"],"blocked")
