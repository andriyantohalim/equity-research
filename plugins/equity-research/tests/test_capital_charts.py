import sys,unittest
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from capital_charts import chart_specs
class CapitalChartTests(unittest.TestCase):
    def test_no_chart_without_cash_data(self):
        with patch("capital_charts.chart_data",return_value=[]):
            self.assertEqual(list(chart_specs({},None,None,None)),[])
        with patch("capital_charts.chart_data",return_value=[{"fcf":None,"gross_cash_returns":None,"net_buybacks":None}]):
            self.assertEqual(list(chart_specs({},None,None,None)),[])
    def test_partial_cash_data(self):
        with patch("capital_charts.chart_data",return_value=[{"fcf":-20,"gross_cash_returns":None,"net_buybacks":0}]):
            self.assertEqual([n for n,_ in chart_specs({},None,None,None)],["capital-cash-deployment.png"])
