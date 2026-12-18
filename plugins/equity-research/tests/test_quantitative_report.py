import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from research import read
from report_model import build_report
class QuantReportTests(unittest.TestCase):
    def test_report(self):
        d=read(Path(__file__).resolve().parents[1]/"examples/synthetic.json")
        m=build_report(d)
        self.assertEqual(m["rating"],"NO_RATING")
        self.assertIn("Fundamental Scorecard",[s["title"] for s in m["sections"]])
        self.assertIn("Financial Distress and Bankruptcy Risk",[s["title"] for s in m["sections"]])
        self.assertIn("earnings_quality",m["quantitative"])
        self.assertEqual(m["quantitative"]["risk_reward"]["flags"],[])
