import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from workflow import plan, check, STAGES
from research import read

class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.d=read(Path(__file__).resolve().parents[1]/"examples/synthetic.json")
        self.ledger=plan(self.d)
    def test_plan_and_pending(self):
        self.assertEqual(set(self.ledger["stages"]),set(STAGES))
        result=check(self.d,self.ledger)
        self.assertEqual(result["status"],"blocked")
        self.assertEqual(result["rating"],"NO_RATING")
    def test_out_of_order(self):
        self.ledger["stages"]["valuation"]={"status":"pass","notes":"test","evidence":["test-only"]}
        result=check(self.d,self.ledger)
        self.assertIn("valuation cannot pass before fundamental",result["issues"])
    def test_snapshot_change(self):
        self.d["security"]["issuer"]="changed"
        self.assertIn("Ledger version, scope or snapshot fingerprint mismatch",check(self.d,self.ledger)["issues"])
    def test_synthetic_cannot_publish(self):
        for k in STAGES:
            self.ledger["stages"][k]={"status":"pass","notes":"fixture","evidence":["fixture"]}
        self.assertEqual(check(self.d,self.ledger)["rating"],"NO_RATING")
    def test_optional_macro_requires_explanation(self):
        self.ledger["stages"]["macro"]["status"]="skipped"
        self.assertIn("Optional limitation must be documented: macro",check(self.d,self.ledger)["issues"])

    def test_industry_dependency(self):
        self.assertIn("industry", self.ledger["stages"])
        self.assertIn("industry", STAGES["valuation"])
        for key in STAGES:
            self.ledger["stages"][key]={"status":"pass","notes":"fixture","evidence":["fixture"]}
        self.ledger["stages"]["industry"]["status"]="partial"
        result=check(self.d,self.ledger)
        self.assertIn("Required stage not passed: industry",result["issues"])
        self.assertEqual(result["rating"],"NO_RATING")

    def test_complete_research_is_not_rating_eligibility(self):
        from unittest.mock import patch
        for k in STAGES:
            self.ledger["stages"][k]={"status":"pass","notes":"fixture","evidence":["fixture"]}
        with patch("workflow.validate",return_value={"errors":[]}), patch("workflow.evaluate",return_value={"research_status":"complete","status":"blocked","rating":"NO_RATING"}):
            result=check(self.d,self.ledger)
        self.assertEqual(result["research_status"],"complete")
        self.assertEqual(result["status"],"ready")
        self.assertEqual(result["rating"],"NO_RATING")
        self.assertEqual(result["candidate"],"NO_RATING")
