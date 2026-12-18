import sys,unittest
from pathlib import Path
from datetime import date
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from compliance_review import template,assess
class ComplianceReviewTests(unittest.TestCase):
    def test_no_default_approval(self):
        r=template("a"*40,"b"*64)
        self.assertEqual(assess(r,"a"*40,"b"*64)["status"],"blocked")
        with self.assertRaises(ValueError):assess(r,"c"*40,"b"*64)
    def test_recorded_review_and_missing_evidence(self):
        r=template("a"*40,"b"*64);r["target_markets"]=["test-only market"]
        for v in r["checks"].values():
            v.update(status="pass",reviewer="Fixture",review_date=date.today().isoformat(),evidence_sha256="c"*64,scope="Synthetic test")
        self.assertEqual(assess(r,"a"*40,"b"*64)["status"],"recorded_review_complete")
        r["checks"]["openai_submission"]["evidence_sha256"]=None
        self.assertEqual(assess(r,"a"*40,"b"*64)["status"],"blocked")
