import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research import read
from acquisition_contract import bind
class AcquisitionContractTests(unittest.TestCase):
    def test_basis_and_missing_periods(self):
        d=read(ROOT/"examples/synthetic.json")
        b=dict(accounting_standard="IFRS",scope="consolidated",reporting_currency=d["security"]["currency"],unit="base",
               source_ids=[d["sources"][0]["id"]],periods=[dict(period_start=None,period_end=x["period_end"],period_type=x["period_type"],flow_basis="unknown") for x in d["financials"]])
        self.assertEqual(bind(d,b)["status"],"partial")
        b["reporting_currency"]="EUR" if d["security"]["currency"]!="EUR" else "USD"
        with self.assertRaises(ValueError):bind(d,b)
