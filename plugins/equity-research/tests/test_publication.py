import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from publication import authorize
from thesis import evaluate
from workflow import plan, check
import test_thesis

class PublicationTests(unittest.TestCase):
    def test_direct_thesis_and_workflow_never_publish(self):
        fixture=test_thesis.ThesisTests()
        d=fixture.fixture()
        fixture.approve(d)
        self.assertEqual(evaluate(d)["rating"],"NO_RATING")
        self.assertEqual(check(d,plan(d))["rating"],"NO_RATING")
        self.assertEqual(authorize(d)["rating"],"NO_RATING")
    def test_malformed_ledger(self):
        d=test_thesis.ThesisTests().fixture()
        self.assertEqual(authorize(d,{"stages":[]})["status"],"blocked")

    def test_research_state_does_not_override_distribution(self):
        from unittest.mock import patch
        ids=("workflow","report","source","data","freshness","input","security","valuation","review")
        checks=[{"id":k,"status":"pass","issues":[]} for k in ids]
        checks.append({"id":"distribution","status":"blocked","issues":["Research-only"]})
        with patch("publication.run_checks",return_value={"status":"blocked","checks":checks,"policy_hash":"test"}):
            result=authorize({})
        self.assertEqual(result["research_status"],"complete")
        self.assertEqual(result["evidence_review"],"reviewed")
        self.assertEqual(result["status"],"blocked")
        self.assertEqual(result["rating"],"NO_RATING")
