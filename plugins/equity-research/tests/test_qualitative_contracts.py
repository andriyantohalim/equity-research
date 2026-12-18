from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research import read
from schema_migration import migrate
from qualitative_contracts import build_result,validate_result,SKILLS

class QualitativeContractsTests(unittest.TestCase):
    def test_unavailable_and_partial(self):
        d=migrate(read(ROOT/"examples/synthetic.json"))
        for skill in SKILLS:
            self.assertEqual(build_result(d,skill)["status"],"unavailable")
        d["sections"].append({"section_id":"news","title":"News","claims":[{"text":"Synthetic example event","kind":"fact","source_ids":["fixture"]}]})
        r=build_result(d,"equity-news-analysis")
        self.assertEqual(r["status"],"partial")
        self.assertEqual(r["source_ids"],["fixture"])
        r["data"]=[{"text":"Changed evidence","kind":"fact","source_ids":["fixture"]}]
        with self.assertRaises(ValueError):
            validate_result(d,r)
