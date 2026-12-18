import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from risk_charts import returns,chart_specs
class RiskChartsTests(unittest.TestCase):
    def test_returns(self):
        r=returns([{"close":100},{"close":110},{"close":99}])
        self.assertAlmostEqual(r[0],.1);self.assertAlmostEqual(r[1],-.1)
    def test_sample_minimum(self):
        self.assertEqual(list(chart_specs({"prices":[{"close":100}]*20},None,None,None)),[])
        self.assertEqual([n for n,_ in chart_specs({"prices":[{"close":100}]*21},None,None,None)],["price-return-distribution.png"])
