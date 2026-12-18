import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from fundamental_charts import series,chart_specs
class FundamentalChartTests(unittest.TestCase):
    def test_missing_not_zero_and_signed_cashflow(self):
        rows=[{"revenue":100,"cfo":10,"capex":20},{"revenue":None,"cfo":5,"capex":None}]
        result={k:v for k,_,_,v in series(rows)}
        self.assertEqual(result["revenue"],[100,None])
        self.assertEqual(result["fcf"],[-10,None])
        self.assertNotIn("net_income",result)
    def test_separate_periods(self):
        d={"financials":[{"period_type":"annual","revenue":5},{"period_type":"quarter","revenue":1}]}
        self.assertEqual(list(chart_specs(d,None,None,None)),[])
        d["financials"].append({"period_type":"quarter","revenue":2})
        self.assertEqual([name for name,_ in chart_specs(d,None,None,None)],["financial-quarterly-dashboard.png"])
