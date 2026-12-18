import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from segment_charts import validate,chart_specs
class SegmentChartsTests(unittest.TestCase):
    def fixture(self):
        r={"id":"1","segment":"A","dimension":"business","period_end":"2025-12-31","period_type":"annual","available_on":"2026-02-01","revenue":100,"currency":"USD","source_ids":["p"]}
        return {"as_of":"2026-12-12","security":{"currency":"USD"},"sources":[{"id":"p"}],"business_segments":[r,dict(r,id="2",segment="B",revenue=80)]}
    def test_no_cross_period_or_scope(self):
        d=self.fixture()
        self.assertEqual(validate(d),[])
        self.assertEqual([n for n,_ in chart_specs(d,None,None,None)],["business-business-revenue.png"])
        d["business_segments"][1]["dimension"]="geography"
        self.assertEqual(list(chart_specs(d,None,None,None)),[])
    def test_future_and_duplicate(self):
        d=self.fixture();d["business_segments"][1]["available_on"]="2027-01-01"
        self.assertTrue(validate(d))
        d=self.fixture();d["business_segments"][1]["segment"]="A"
        self.assertTrue(validate(d))
