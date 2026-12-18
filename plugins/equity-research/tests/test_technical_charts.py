import sys,unittest,importlib.util,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from technical_charts import window,make_recent,weekly_ohlcv

class TechnicalChartTests(unittest.TestCase):
    def test_weekly_aggregation_preserves_observations(self):
        r={"date":"2026-12-07","open":2,"high":4,"low":1,"close":3,"volume":100,"source_id":"a"}
        s=dict(r,date="2026-12-08",open=3,high=5,close=4,volume=200,source_id="b")
        t=dict(r,date="2026-12-14",source_id="c")
        weekly=weekly_ohlcv([r,s,t])
        self.assertEqual(len(weekly),2)
        self.assertEqual(weekly[0],{"date":"2026-12-08","open":2,"high":5,"low":1,"close":4,"volume":300,"source_id":"b","source_ids":["a","b"]})

    def test_window_preserves_alignment(self):
        p=[{"date":str(i)} for i in range(10)]
        t=[{"date":str(i),"sma20":i} for i in range(10)]
        self.assertEqual(window(p,t,3),(p[-3:],t[-3:]))
        with self.assertRaises(ValueError):
            window(p,list(reversed(t)),3)
        with self.assertRaises(ValueError):
            window(p,t,0)

    @unittest.skipUnless(importlib.util.find_spec("mplfinance"),"optional chart dependency absent")
    def test_recent_chart_png(self):
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from report_charts import save_chart
        from report_quality import inspect_chart
        from research import read,technical
        d=read(Path(__file__).resolve().parents[1]/"examples/synthetic.json")
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"recent.png"
            save_chart(plt,path,lambda:make_recent(d,technical(d),lambda *a:None,lambda d:"Synthetic",20))
            self.assertEqual(inspect_chart(path)["file"],"recent.png")
