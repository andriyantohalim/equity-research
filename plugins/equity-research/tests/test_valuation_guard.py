import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from valuation_guard import valuation_guard
from guardrail_engine import load_policy
import test_thesis

class ValuationGuardTests(unittest.TestCase):
    def test_missing_sector_and_rationale(self):
        d=test_thesis.ThesisTests().fixture()
        issues=valuation_guard(d,{},load_policy())
        self.assertTrue(any("classification" in x for x in issues))
        self.assertTrue(any("rationale" in x for x in issues))
    def test_spread_and_bridge(self):
        d=test_thesis.ThesisTests().fixture()
        d["valuation"][0]["growth"]=d["valuation"][0]["wacc"]-.001
        d["valuation"][0]["shares"]*=2
        issues=valuation_guard(d,{},load_policy())
        self.assertTrue(any("spread" in x for x in issues))
        self.assertTrue(any("bridge" in x for x in issues))
