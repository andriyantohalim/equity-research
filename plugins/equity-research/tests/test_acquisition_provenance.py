import copy,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research import read
from acquisition_provenance import provenance
from guardrail_engine import digest
class ProvenanceTests(unittest.TestCase):
    def test_conflict_missing_and_snapshot_binding(self):
        d=read(ROOT/"examples/synthetic.json")
        basis=dict(accounting_standard="US_GAAP",scope="consolidated",reporting_currency="USD",unit="base",source_ids=["fixture"],periods=[dict(period_start=r["period_end"][:4]+"-01-01",period_end=r["period_end"],period_type=r["period_type"],flow_basis="standalone") for r in d["financials"]])
        market=dict(price_basis=d["price_basis"],volume_convention="raw_shares",session_scope="regular",exchange_timezone="UTC",source_ids=["fixture"],calendar_source_ids=["fixture"])
        reference=copy.deepcopy(d)
        reference["financials"][0]["revenue"]+=1
        result=provenance(d,basis,market,[r["date"] for r in d["prices"]],rounding_unit=1,reference=reference)
        self.assertEqual(result["status"],"conflicting")
        self.assertEqual(result["snapshot_sha256"],digest(d))
        self.assertEqual(result["market"]["status"],"partial")
        self.assertTrue(any(x["status"]=="missing" and x["source_id"] is None for x in result["financial_metrics"]))
        self.assertEqual(result["verification"],"not_independently_verified")
