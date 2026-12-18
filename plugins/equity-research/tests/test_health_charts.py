import sys,unittest
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from health_charts import chart_specs,history
class HealthChartTests(unittest.TestCase):
    def test_absent_and_not_applicable(self):
        self.assertEqual(history({}),[])
        self.assertEqual(list(chart_specs({},None,None,None)),[])
    def test_missing_scores_and_variants(self):
        absent={"score":None}
        def result(score,variant):
            return {"altman":{"score":score,"model":variant},"beneish":absent,"piotroski":absent}
        with patch("health_charts.history",return_value=[("2023",result(2,"A")),("2024",result(3,"B"))]):
            self.assertEqual(list(chart_specs({},None,None,None)),[])
        with patch("health_charts.history",return_value=[("2023",result(2,"A")),("2024",result(None,"A"))]):
            self.assertEqual([n for n,_ in chart_specs({},None,None,None)],["health-altman-history.png"])
