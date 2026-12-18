from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research import read,validate,fundamentals
from availability import record,coverage_lines

class AvailabilityTests(unittest.TestCase):
    def setUp(self):
        self.d=read(ROOT/"examples/synthetic.json")
        self.d["schema_version"]=2

    def test_blocked_prices_do_not_block_fundamentals(self):
        self.d["prices"]=[]
        self.d["data_availability"]={"datasets":{"prices":record("access_denied","Provider blocked access",[{"provider":"authorized feed","outcome":"access_denied"}])}}
        self.assertEqual(validate(self.d)["status"],"partial")
        self.assertAlmostEqual(fundamentals(self.d)[1]["gross_margin"],.5)
        self.assertTrue(any("access_denied" in x for x in coverage_lines(self.d)))

    def test_missing_reason_and_contradiction(self):
        self.d["data_availability"]={"datasets":{"prices":record("missing","No data")}}
        self.assertEqual(validate(self.d)["status"],"blocked")
        self.d["prices"]=[]
        self.d["data_availability"]["datasets"]["prices"]=record("missing")
        self.assertEqual(validate(self.d)["status"],"blocked")

    def test_empty_snapshot_valid_partial(self):
        self.d.update(financials=[],prices=[],sources=[],valuation=[],sections=[])
        self.d["data_availability"]={"datasets":{k:record("missing","Not available") for k in ("financials","prices","valuation")}}
        self.assertEqual(validate(self.d)["status"],"partial")
