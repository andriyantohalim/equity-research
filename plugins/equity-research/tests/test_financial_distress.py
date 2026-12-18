import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from financial_distress import altman, ohlson
class DistressTests(unittest.TestCase):
    def setUp(self):
        self.row=dict(assets=100,current_assets=40,current_liabilities=20,retained_earnings=25,operating_income=12,market_cap_at_period_end=40,liabilities=50,equity=50,revenue=120)
    def test_original(self):
        z=altman(self.row,"public_manufacturing")
        self.assertAlmostEqual(z["value"],2.666)
        self.assertEqual(z["classification"],"grey_zone")
    def test_variants(self):
        self.assertAlmostEqual(altman(self.row,"private_manufacturing")["value"],2.34559)
        self.assertAlmostEqual(altman(self.row,"nonmanufacturing")["value"],3.9834)
    def test_missing(self):
        del self.row["market_cap_at_period_end"]
        self.assertIsNone(altman(self.row,"public_manufacturing")["value"])
        self.assertEqual(altman(self.row,"financial")["status"],"not_applicable")
        self.assertIsNone(ohlson(self.row,{},"public_manufacturing")["model_implied_probability"])
