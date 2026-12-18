import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from fundamental_scorecard import piotroski, dimension
class ScorecardTests(unittest.TestCase):
    def test_complete(self):
        p=dict(assets=100,opening_assets=100,net_income=5,cfo=6,long_term_debt=30,current_assets=30,current_liabilities=20,gross_profit=30,revenue=100)
        r=dict(assets=100,net_income=10,cfo=12,long_term_debt=20,current_assets=40,current_liabilities=20,gross_profit=50,revenue=120,shares_issued=0)
        self.assertEqual(piotroski(r,p)["value"],9)
        del r["shares_issued"]
        self.assertIsNone(piotroski(r,p)["value"])
        self.assertEqual(piotroski(r,p)["known"],8)
    def test_no_partial_score(self):
        self.assertIsNone(dimension({"a":True,"b":None})["score"])
