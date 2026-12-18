import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from beneish import calculate
from test_piotroski import f_fixture


def m_fixture():
    d=f_fixture()
    for r in d["financial_health"]["annual"]:
        r.update(assets=100,liabilities=50,equity=50,current_assets=30,current_liabilities=20,
                 revenue=100,gross_profit=40,receivables=10,net_ppe=50,depreciation=5,
                 sga=10,long_term_debt=20,income_continuing=10,cfo=10)
    return d


class BeneishTests(unittest.TestCase):
    def test_stationary(self):
        r=calculate(m_fixture())
        self.assertAlmostEqual(r["score"],-2.48)
        self.assertEqual(r["screen"],"below_or_at_cutoff")
        self.assertEqual(r["components"]["TATA"],0)
    def test_accrual_flag(self):
        d=m_fixture()
        d["financial_health"]["annual"][-1]["cfo"]=-10
        r=calculate(d)
        self.assertAlmostEqual(r["score"],-2.48+4.679*.2)
        self.assertEqual(r["screen"],"elevated_screen")
    def test_missing_and_zero_denominator(self):
        d=m_fixture()
        del d["financial_health"]["annual"][-1]["sga"]
        r=calculate(d)
        self.assertIsNone(r["score"])
        self.assertIn("SGAI",r["missing"])
        d=m_fixture()
        d["financial_health"]["annual"][-2]["receivables"]=0
        self.assertIsNone(calculate(d)["score"])
    def test_excluded(self):
        d=m_fixture()
        d["financial_health"]["sector"]="reit"
        self.assertIsNone(calculate(d)["score"])
