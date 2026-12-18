import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from report_usefulness import assess
class UsefulnessTests(unittest.TestCase):
    def test_available_but_hidden(self):
        d={"as_of":"2026-12-12","prices":[{"date":"2026-12-11","source_id":"p"}]}
        r={"format":"pdf","exhibits":{"selected":[]}}
        self.assertEqual(assess(d,{},[r],[])["status"],"blocked")
        r["exhibits"]["selected"]=["price-recent.png"]
        v=assess(d,{},[r],[])
        self.assertEqual(v["status"],"independent_review_required")
        self.assertIsNone(v["score"])
    def test_unavailable_is_not_a_failure(self):
        d={"as_of":"2026-12-12","prices":[]}
        r=assess(d,{},[{"format":"html","exhibits":{"selected":[]}}],[])
        self.assertEqual(r["checks"][0]["status"],"unavailable")
        self.assertEqual(sum(r["rubric_weights"].values()),100)
