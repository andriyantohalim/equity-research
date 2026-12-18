from pathlib import Path
import sys
import tempfile
import unittest
from hypothesis import given, settings, strategies as st
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research import read,validate
from schema_migration import migrate
from schema_validator import validate_contract

class SchemaProperties(unittest.TestCase):
    @settings(max_examples=30,deadline=None)
    @given(st.one_of(st.text(),st.booleans(),st.lists(st.integers(),max_size=3),st.dictionaries(st.text(),st.integers(),max_size=2)))
    def test_wrong_numeric_types(self,value):
        d=migrate(read(ROOT/"examples/synthetic.json"))
        d["financials"][0]["revenue"]=value
        self.assertEqual(validate(d)["status"],"blocked")

    @settings(max_examples=25,deadline=None)
    @given(st.sampled_from(["revenue","net_income","cfo","capex","gross_profit","cash","debt"]))
    def test_missing_optional_metric(self,key):
        d=migrate(read(ROOT/"examples/synthetic.json"))
        d["financials"][0][key]=None
        self.assertFalse(validate(d)["errors"])

    def test_nonfinite_and_huge(self):
        d=migrate(read(ROOT/"examples/synthetic.json"))
        d["extensions"]={"value":float("inf")}
        self.assertTrue(validate_contract("research.schema.json",d))
        d["extensions"]={"value":10**1000}
        self.assertTrue(validate_contract("research.schema.json",d))
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/"bad.json"
            path.write_text('{"value":1e999}')
            with self.assertRaises(ValueError):
                read(path)
