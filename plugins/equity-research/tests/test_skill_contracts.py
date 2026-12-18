from pathlib import Path
import copy
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research import read,validate,fundamentals,technical
from skill_contracts import build_result,validate_result

class SkillContractsTests(unittest.TestCase):
    def setUp(self):
        self.d=read(ROOT/"examples/synthetic.json")
        self.d["schema_version"]=2
    def test_partial_metric_and_reconciliation(self):
        self.d["financials"][1]["net_income"]=None
        result=build_result(self.d,"fundamentals",fundamentals(self.d),validate(self.d))
        self.assertEqual(result["status"],"partial")
        self.assertIsNone(result["data"][1]["net_margin"])
        self.assertAlmostEqual(result["data"][1]["gross_margin"],.5)
        result["data"][1]["gross_margin"]=.9
        with self.assertRaises(ValueError):
            validate_result(self.d,result)
    def test_empty_and_changed_snapshot(self):
        self.d["prices"]=[]
        result=build_result(self.d,"technical",technical(self.d),validate(self.d))
        self.assertEqual(result["status"],"unavailable")
        newer=copy.deepcopy(self.d)
        newer["as_of"]="2026-01-06"
        with self.assertRaises(ValueError):
            validate_result(newer,result)
