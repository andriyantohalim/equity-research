import unittest,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from skill_output import check
from research import read
from guardrail_engine import digest
class SkillOutputTests(unittest.TestCase):
    def test_binding_and_value(self):
        d=read(ROOT/"examples/synthetic.json")
        r=dict(version=1,skill="fundamental-analysis",snapshot_sha256=digest(d),status="complete_candidate",observations=[{"pointer":"/financials/0/revenue","value":1000}],findings=[],rating="NO_RATING")
        self.assertEqual(check(d,r)["status"],"structural_pass")
        r["observations"][0]["value"]=999
        with self.assertRaises(ValueError):check(d,r)
        r["observations"]=[];r["rating"]="BUY"
        with self.assertRaises(ValueError):check(d,r)
