import unittest
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from research import read, validate, dcf
from valuation_metrics import calculate

class ValuationMetricsTests(unittest.TestCase):
    def setUp(self):
        self.d=read(Path(__file__).resolve().parents[1]/"examples/synthetic.json")
        self.d["price_basis"]="raw"
        self.d["prices"][-1].update(date=self.d["as_of"],open=10,high=10,low=10,close=10)
        self.d["market_valuation"]={"currency":"USD","price_date":self.d["as_of"],"balance_date":"2025-01-01","earnings_period_end":"2025-01-01","available_on":self.d["as_of"],"latest_completed_session_verified":True,"shares_outstanding":100,"cash":100,"debt":300,"preferred_equity":0,"noncontrolling_interest":0,"other_nonoperating_assets":0,"earnings_basis":"FY","source_ids":["fixture"],"basis_note":"Synthetic only","revenue":500,"ebitda":100,"eps":2,"book_equity":500,"free_cash_flow":100}
        self.d["relative_valuation"]=[{"method":"ev_ebitda","multiple":15,"benchmark_date":self.d["as_of"],"earnings_basis":"FY","source_ids":["fixture"],"benchmark_note":"Synthetic benchmark"}]
    def test_observed_and_relative(self):
        self.assertFalse(validate(self.d)["errors"])
        out=calculate(self.d)
        self.assertEqual(out["market"]["market_cap"],1000)
        self.assertEqual(out["market"]["enterprise_value"],1200)
        self.assertEqual(out["market"]["multiples"]["ev_ebitda"],12)
        self.assertEqual(out["market"]["multiples"]["pe"],5)
        self.assertEqual(out["relative"][0]["fair_value_per_share"],13)
    def test_missing_bridge(self):
        self.d["market_valuation"]["cash"]=None
        self.assertIsNone(calculate(self.d)["market"]["enterprise_value"])
        self.assertIsNone(calculate(self.d)["relative"][0]["fair_value_per_share"])
    def test_bad_basis(self):
        self.d["relative_valuation"][0]["earnings_basis"]="TTM"
        self.assertTrue(validate(self.d)["errors"])
    def test_adjusted_price_rejected(self):
        self.d["price_basis"]="total_return_adjusted"
        self.assertTrue(validate(self.d)["errors"])
    def test_dcf_bridge(self):
        x=dcf({"fcff":[100],"wacc":.1,"growth":0,"cash":20,"debt":10,"shares":10})
        self.assertAlmostEqual(x["pv_fcff"]+x["pv_terminal_value"],x["enterprise_value"])
        self.assertAlmostEqual(x["per_share"],101)
        self.assertAlmostEqual(x["forecast"][0]["pv_fcff"],100/1.1)
