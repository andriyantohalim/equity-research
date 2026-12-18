import copy
from pathlib import Path
import sys
import unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research import read, validate
from schema_validator import registry, validate_contract

class SchemaTests(unittest.TestCase):
    def setUp(self):
        self.d = read(ROOT/"examples/synthetic.json")
        self.d["schema_version"] = 2

    def test_definitions_and_fixture(self):
        self.assertGreaterEqual(len(registry()[0]),5)
        self.assertEqual(validate_contract("research.schema.json",self.d),[])
        self.assertFalse(validate(self.d)["errors"])

    def test_missing_values_and_unknown_fields(self):
        self.d["financials"][0]["revenue"] = None
        self.assertFalse(validate(self.d)["errors"])
        self.d["financials"][0]["reveneu"] = 1
        self.assertEqual(validate(self.d)["status"],"blocked")

    def test_wrong_types_dates_and_versions(self):
        for key,value in (("as_of","2026-02-30"),("schema_version",3),("schema_version",True)):
            d = copy.deepcopy(self.d)
            d[key] = value
            self.assertEqual(validate(d)["status"],"blocked")
        self.d["financials"][0]["revenue"] = "123"
        self.assertTrue(validate(self.d)["errors"])

    def test_legacy_not_mutated(self):
        self.d.pop("schema_version")
        before = copy.deepcopy(self.d)
        self.assertFalse(validate(self.d)["errors"])
        self.assertEqual(before,self.d)
