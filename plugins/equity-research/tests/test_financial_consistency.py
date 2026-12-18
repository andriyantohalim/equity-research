import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from financial_consistency import check
from research import read
class ConsistencyTests(unittest.TestCase):
    def setUp(self):
        self.d=read(ROOT/"examples/synthetic.json")
        self.row=dict(dataset="fundamentals",period=self.d["financials"][0]["period_end"],metric="fcf",value=130,source_id="fixture",absolute_tolerance=0)
    def test_matching_and_incorrect_fcf(self):
        self.assertEqual(check(self.d,[self.row])["status"],"consistent")
        self.assertEqual(check(self.d,[dict(self.row,value=131)])["status"],"blocked")
        self.assertEqual(check(self.d,[])["status"],"partial")
    def test_unknown_value_and_negative_rsi(self):
        claim=dict(self.row,dataset="technical",period=self.d["prices"][0]["date"],metric="sma200",value=1)
        self.assertEqual(check(self.d,[claim])["rows"][0]["status"],"unsupported")
        with self.assertRaises(ValueError):check(self.d,[dict(claim,metric="rsi14",value=-39.3)])
        with self.assertRaises(ValueError):check(self.d,[dict(self.row,source_id="unknown")])
