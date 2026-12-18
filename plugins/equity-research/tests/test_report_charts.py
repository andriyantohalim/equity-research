import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from report_charts import chart_section,currency_scale

class ChartDesignTests(unittest.TestCase):
    def test_routing(self):
        self.assertEqual(chart_section("valuation-bridge.png"),"Valuation Analysis")
        self.assertEqual(chart_section("competitive-market-share.png"),"Competitive Analysis")
        self.assertEqual(chart_section("price-technical.png"),"Technical Analysis")
    def test_scale(self):
        self.assertEqual(currency_scale([None,-2e9,1]),(1e9,"bn"))
        self.assertEqual(currency_scale([None,float("nan")]),(1,""))
