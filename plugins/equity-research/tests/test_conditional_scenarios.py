import sys,unittest,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"scripts"))
from research import read
from conditional_scenarios import build
class ConditionalScenariosTests(unittest.TestCase):
    def test_no_price_required(self):
        d=read(ROOT/"examples/synthetic.json");d["prices"]=[];d.pop("market_valuation",None);d.pop("relative_valuation",None)
        source=[d["sources"][0]["id"]]
        assumptions=dict(as_of=d["as_of"],currency=d["security"]["currency"],bridge=dict(cash=10,debt=20,shares=10,other_equity_adjustments=0,balance_date=d["as_of"],shares_date=d["as_of"],available_on=d["as_of"],source_ids=source,basis_note="Synthetic dated share denominator"),scenarios={})
        for name,g in (("bear",0),("base",.1),("bull",.2)):
            assumptions["scenarios"][name]=dict(revenue=100,noncash_working_capital=10,years=[dict(revenue_growth=g,ebit_margin=.2,tax_rate=.25,da_pct_revenue=.05,capex_pct_revenue=.04,noncash_wc_pct_revenue=.1)],wacc=.1,growth=.02,source_ids=source,rationale="Synthetic scenario")
        out,r=build(d,assumptions)
        self.assertEqual(len(r["valuation"]),3)
        self.assertEqual(out["prices"],[])
        self.assertEqual(r["rating"],"NO_RATING")
        self.assertAlmostEqual(r["forecasts"]["bear"][0]["fcff"],16)
        bad=copy.deepcopy(assumptions);bad["scenarios"]["base"]["growth"]=.1
        with self.assertRaises(ValueError):build(d,bad)
