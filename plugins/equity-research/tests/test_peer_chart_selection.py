import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from competitive_charts import latest_unambiguous,scale_metric
class PeerChartSelectionTests(unittest.TestCase):
    def test_no_arbitrary_scope_choice(self):
        a={"metric":"pe","period_end":"2026-12-01","scope":"A"}
        b=dict(a,scope="B")
        self.assertEqual(latest_unambiguous([a,b]),{})
        self.assertEqual(latest_unambiguous([a,dict(b,period_end="2026-11-01")]),{"pe":a})
    def test_units(self):
        self.assertEqual(scale_metric("operating_margin",[.3],"NA"),(100,"%"))
        self.assertEqual(scale_metric("pe",[12],"NA"),(1,"x"))
        scale,unit=scale_metric("revenue",[2e9],"USD")
        self.assertEqual(unit,"USD bn");self.assertAlmostEqual(scale*2e9,2)
