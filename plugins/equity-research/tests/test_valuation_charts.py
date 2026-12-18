import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from valuation_charts import chart_specs

class ChartSpecsTests(unittest.TestCase):
    def test_no_invented_chart(self):
        self.assertEqual(list(chart_specs({"security":{"currency":"USD"}},[],{},None,None,None)),[])
    def test_chart_selection(self):
        d={"security":{"currency":"USD"},"valuation":[{"name":"base"}]}
        v=[{"name":"base","sensitivity":[{"wacc":.1,"growth":.02,"per_share":10}]}]
        self.assertEqual([x[0] for x in chart_specs(d,v,{},None,None,None)],["valuation-bridge.png","valuation-sensitivity.png","valuation-methods.png"])
