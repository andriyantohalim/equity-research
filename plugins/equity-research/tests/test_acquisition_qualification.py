import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"scripts"))
from research import read
from acquisition_qualification import market,reconcile
class AcquisitionQualificationTests(unittest.TestCase):
    def test_calendar_and_basis(self):
        d=read(ROOT/"examples/synthetic.json");ids=[d["sources"][0]["id"]]
        m=dict(price_basis=d["price_basis"],volume_convention="raw_shares",session_scope="regular",exchange_timezone="America/New_York",source_ids=ids,calendar_source_ids=ids)
        dates=[r["date"] for r in d["prices"]]
        self.assertEqual(market(d,m,dates,target=2)["status"],"qualification_candidate")
        self.assertEqual(market(d,m,dates,target=len(dates)+1)["status"],"partial")
        m["price_basis"]="unknown"
        self.assertEqual(market(d,m,dates,target=2)["status"],"partial")
    def test_balance_checks(self):
        d=read(ROOT/"examples/synthetic.json")
        basis=dict(accounting_standard="US_GAAP",scope="consolidated",reporting_currency=d["security"]["currency"],unit="base",source_ids=[d["sources"][0]["id"]],periods=[dict(period_start=None,period_end=r["period_end"],period_type=r["period_type"],flow_basis="unknown") for r in d["financials"]])
        result=reconcile(d,basis,rounding_unit=1)
        self.assertEqual(len(result["checks"]),len(d["financials"]))
        self.assertEqual(result["status"],"partial")
