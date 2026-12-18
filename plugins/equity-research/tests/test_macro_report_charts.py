import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from macro_report_charts import series
class MacroReportChartsTests(unittest.TestCase):
    def test_latest_vintages_and_no_conflicts(self):
        r={"indicator":"CPI","geography":"US","unit":"index","kind":"actual","period_end":"2025-01-31","available_on":"2025-02-01","value":1,"source_ids":["a"]}
        d={"macro_observations":[r,dict(r,value=2,available_on="2025-02-10"),dict(r,period_end="2025-02-28",available_on="2025-03-01",value=3),dict(r,kind="forecast",value=100)]}
        self.assertEqual([x["value"] for x in series(d)[("CPI","US","index")]],[2,3])
        d["macro_observations"].append(dict(r,value=4,available_on="2025-02-10"))
        self.assertEqual(series(d),{})
