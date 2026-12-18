import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from competitive_charts import chart_specs
from research import read

class CompetitiveChartTests(unittest.TestCase):
    def test_chart_specs(self):
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        d=read(Path(__file__).resolve().parents[1]/"examples/competitive-synthetic.json")
        specs=dict(chart_specs(d,plt,lambda *args:None,lambda d:"SYNTHETIC"))
        self.assertIn("competitive-operating-margin.png",specs)
        self.assertIn("competitive-trend-operating-margin.png",specs)
        for make in specs.values():
            fig=make()
            try:
                self.assertTrue(fig.axes)
            finally:
                plt.close(fig)

    def test_matrix_and_scatter(self):
        import copy
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        d=read(Path(__file__).resolve().parents[1]/"examples/competitive-synthetic.json")
        rows=copy.deepcopy(d["competitive_analysis"]["observations"][-4:])
        for r in rows:
            r.update(metric="revenue_growth",basis="FY revenue growth")
        multiples=copy.deepcopy(rows)
        for r in multiples:
            r.update(metric="pe",basis="FY P/E",value=20+r["value"],session_note="Controlled historical synchronized session")
        d["competitive_analysis"]["observations"].extend(rows+multiples)
        specs=dict(chart_specs(d,plt,lambda *args:None,lambda d:"SYNTHETIC"))
        for name in ("competitive-peer-heatmap.png","competitive-growth-valuation.png"):
            self.assertIn(name,specs)
            fig=specs[name]()
            try:
                self.assertTrue(fig.axes)
            finally:
                plt.close(fig)
