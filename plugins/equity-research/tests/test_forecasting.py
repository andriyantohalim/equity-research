import unittest
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from forecasting import wacc,fcff_forecast

class ForecastTests(unittest.TestCase):
    def test_wacc(self):
        c=wacc(80,20,.04,1.2,.05,.06,.25)
        self.assertAlmostEqual(c["wacc"],.089)
        self.assertAlmostEqual(c["cost_of_equity"],.1)
    def test_driver_bridge(self):
        y={"revenue_growth":.1,"ebit_margin":.2,"tax_rate":.25,"da_pct_revenue":.03,"capex_pct_revenue":.05,"noncash_wc_pct_revenue":.1}
        rows=fcff_forecast(100,10,[y])
        self.assertAlmostEqual(rows[0]["fcff"],13.3)
        self.assertAlmostEqual(rows[0]["delta_noncash_working_capital"],1)
    def test_invalid(self):
        with self.assertRaises(ValueError): wacc(0,20,.04,1.2,.05,.06,.25)
        with self.assertRaises(ValueError): wacc(80,20,.04,float("nan"),.05,.06,.25)
        with self.assertRaises(ValueError): fcff_forecast(100,10,[])
