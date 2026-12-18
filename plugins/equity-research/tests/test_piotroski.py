import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from piotroski import calculate
from test_altman import fixture


def f_fixture():
    d=fixture()
    x=d["financial_health"]
    template=x["annual"][0]
    rows=[]
    for y,a,ni,cfo,rev,gp,debt,ca,cl in [(2022,100,5,6,80,24,30,30,20),
        (2023,110,8,9,100,30,25,35,20),(2024,120,12,15,132,44,20,45,20)]:
        rows.append({**template,"period_start":f"{y}-01-01","period_end":f"{y}-12-31",
            "available_on":f"{y+1}-03-01","assets":a,"liabilities":a-50,"equity":50,
            "income_continuing":ni,"cfo":cfo,"revenue":rev,"gross_profit":gp,
            "long_term_debt":debt,"current_assets":ca,"current_liabilities":cl,
            "market_equity_date":f"{y}-12-31","equity_offering":False})
    x["annual"]=rows
    return d


class PiotroskiTests(unittest.TestCase):
    def test_nine(self):
        r=calculate(f_fixture())
        self.assertEqual(r["score"],9)
        self.assertEqual(r["observed"],9)
    def test_missing_not_zero(self):
        d=f_fixture()
        del d["financial_health"]["annual"][-1]["equity_offering"]
        r=calculate(d)
        self.assertIsNone(r["score"])
        self.assertEqual(r["possible_range"],[8,9])
    def test_negative_signals(self):
        d=f_fixture()
        d["financial_health"]["annual"][-1].update(cfo=-1,equity_offering=True)
        self.assertEqual(calculate(d)["score"],6)
    def test_gap(self):
        d=f_fixture()
        d["financial_health"]["annual"].pop(1)
        r=calculate(d)
        self.assertIsNone(r["score"])
        self.assertIsNone(r["components"]["improving_roa"])
