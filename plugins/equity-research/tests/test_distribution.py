import sys
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from guardrail_engine import load_policy,ratings_enabled
from publication import distribution_guard,authorize
from thesis import evaluate
import test_thesis

class DistributionTests(unittest.TestCase):
    def test_public_blocks_candidates(self):
        p=load_policy()
        p["publication"]["distribution"]="public_research_only"
        d=test_thesis.ThesisTests().fixture()
        test_thesis.ThesisTests().approve(d)
        self.assertFalse(ratings_enabled(p))
        self.assertTrue(distribution_guard(d,None,p))
        with patch("guardrail_engine.load_policy",return_value=p),patch("publication.load_policy",return_value=p):
            result=evaluate(d)
            self.assertEqual(result["candidate"],"NO_RATING")
            self.assertNotIn("reviewed_candidate",result)
            decision=authorize(d)
            self.assertEqual(decision["rating"],"NO_RATING")
            self.assertTrue(any(x["id"]=="distribution" and x["status"]=="blocked" for x in decision["checks"]))
    def test_unknown_distribution_blocked(self):
        self.assertFalse(ratings_enabled({}))

    def test_legacy_private_policy_cannot_enable_ratings(self):
        p=load_policy()
        p["publication"]["distribution"]="private_research"
        self.assertFalse(ratings_enabled(p))
        d=test_thesis.ThesisTests().fixture()
        test_thesis.ThesisTests().approve(d)
        with patch("guardrail_engine.load_policy",return_value=p):
            self.assertEqual(evaluate(d)["candidate"],"NO_RATING")
            self.assertEqual(authorize(d)["rating"],"NO_RATING")
