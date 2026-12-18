"""Synthetic reference calculations through the snapshot, not live-source validation."""
import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from research import read,validate
from quantitative_report import calculate
class FullQuantTests(unittest.TestCase):
    def test_operating_company(self):
        d=read(Path(__file__).resolve().parents[1]/"examples/synthetic.json")
        d["security"]["analytics_profile"]="public_manufacturing"
        for r in d["financials"]:
            r.update(retained_earnings=200,market_cap_at_period_end=1000,long_term_debt=200,shares_issued=0,
                     receivables=100,ppe_net=300,depreciation=20,sga=50,income_continuing_operations=r["net_income"])
        self.assertFalse(validate(d)["errors"])
        q=calculate(d)
        self.assertIsNotNone(q["distress"]["periods"][-1]["altman"]["value"])
        self.assertIsNotNone(q["scorecard"]["periods"][-1]["piotroski"]["value"])
        self.assertIsNotNone(q["earnings_quality"]["periods"][-1]["beneish"]["value"])
        d["security"]["analytics_profile"]="financial"
        q=calculate(d)
        self.assertEqual(q["distress"]["periods"][-1]["altman"]["status"],"not_applicable")
        self.assertEqual(q["risk_reward"]["flags"],[])
    def test_invalid_extension(self):
        d=read(Path(__file__).resolve().parents[1]/"examples/synthetic.json")
        d["financials"][0]["retained_earnings"]=True
        self.assertTrue(validate(d)["errors"])
