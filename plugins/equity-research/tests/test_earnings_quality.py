import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from earnings_quality import beneish, accrual
class EarningsQualityTests(unittest.TestCase):
    def test_flat(self):
        r=dict(assets=100,current_assets=30,ppe_net=40,receivables=10,revenue=100,gross_profit=40,depreciation=5,sga=10,current_liabilities=20,long_term_debt=20,income_continuing_operations=12,net_income=12,cfo=10)
        self.assertAlmostEqual(beneish(r,r)["value"],-2.38642)
        self.assertAlmostEqual(accrual(r,r),.02)
        del r["receivables"]
        self.assertIsNone(beneish(r,r)["value"])
    def test_missing_prior(self):
        self.assertIsNone(accrual({"assets":100,"net_income":5,"cfo":3},{}))
