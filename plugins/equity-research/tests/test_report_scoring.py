"""Synthetic test-only review records do not constitute real review evidence."""
import copy,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from report_scoring import template,evaluate,RUBRIC

class ReportScoringTests(unittest.TestCase):
    def setUp(self):
        self.inspection=dict(status="structural_pass",snapshot_sha256="a"*64,audit_sha256="b"*64,
                             synthetic=False,formats=["docx","html","pdf","pptx","xlsx"])
        self.review=template(self.inspection)
    def completed(self):
        r=copy.deepcopy(self.review)
        r.update(reviewer="Fixture reviewer",review_mode="human",independence_attested=True)
        for row in r["dimensions"].values():row.update(score=5,evidence="test-only evidence")
        for row in r["critical"].values():row.update(status="pass",evidence="test-only evidence")
        return r
    def test_unreviewed_is_blocked(self):
        result=evaluate(self.inspection,self.review)
        self.assertEqual(result["status"],"blocked")
        self.assertIsNone(result["score"])
    def test_weighted_score_and_critical_override(self):
        r=self.completed()
        self.assertEqual(evaluate(self.inspection,r)["score"],100)
        r["dimensions"]["accuracy_and_evidence"]["score"]=4
        self.assertEqual(evaluate(self.inspection,r)["score"],94)
        r["dimensions"]["accuracy_and_evidence"]["score"]=2
        self.assertEqual(evaluate(self.inspection,r)["status"],"blocked")
        r=self.completed();r["critical"]["material_facts_reconciled"]["status"]="fail"
        self.assertEqual(evaluate(self.inspection,r)["status"],"blocked")
    def test_no_self_certification_or_synthetic_release(self):
        r=self.completed();r["review_mode"]="self_review"
        self.assertIsNone(evaluate(self.inspection,r)["score"])
        r=self.completed();r["synthetic"]=True
        self.assertEqual(evaluate(dict(self.inspection,synthetic=True),r)["status"],"blocked")
        r=self.completed();r["dimensions"]["readability"]["score"]=True
        self.assertIsNone(evaluate(self.inspection,r)["score"])
    def test_exact_artifact_binding(self):
        r=self.completed();r["audit_sha256"]="c"*64
        with self.assertRaises(ValueError):evaluate(self.inspection,r)
        self.assertEqual(sum(RUBRIC.values()),100)
