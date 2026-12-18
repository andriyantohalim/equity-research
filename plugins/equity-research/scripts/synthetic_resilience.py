"""Offline fault-injection harness using real acquisition and validation functions."""
import argparse
import json
from pathlib import Path
from synthetic_fixtures import fixture
from provider_adapters import acquire,Binding
from acquisition_fallback import ProviderUnavailable,recovery_plan
from source_reconciliation import compare
from research import fundamentals,technical,valuation,validate
from guardrail_engine import digest

def exercise():
    full=fixture("full")["snapshot"]
    seed={k:full[k] for k in ("security","as_of","synthetic","sources","price_basis")}
    seed.update(financials=[],prices=[])
    inventory=[dict(id=name,kind=kind,datasets=datasets,authorized=True,read_only=True,instrument_only=True,contract_verified=True)
               for name,kind,datasets in (("preferred","structured",["prices"]),("alternate","secondary",["prices"]),("filings","primary",["financials"]))]
    calls=[]
    def denied():
        calls.append("preferred")
        raise ProviderUnavailable("access_denied","Synthetic denied")
    def missing():
        calls.append("alternate")
        raise ProviderUnavailable("missing","Synthetic missing")
    def filings():
        calls.append("filings")
        return full
    snapshot,receipt=acquire(seed,inventory,[Binding("preferred","prices",denied),Binding("alternate","prices",missing),Binding("filings","financials",filings)])
    conflicts=fixture("conflicting_data")
    reconciliation=compare(conflicts["reference"],conflicts["snapshot"])
    def conflict():raise ProviderUnavailable("conflicting","Synthetic conflict")
    def forbidden():raise AssertionError("Conflict must not be hidden by fallback")
    _,conflict_receipt=acquire(seed,inventory,[Binding("preferred","prices",conflict),Binding("alternate","prices",forbidden)],datasets=["prices"])
    retry=recovery_plan("prices",inventory,receipt["datasets"]["prices"]["attempts"])
    passed=(calls==["filings","preferred","alternate"] and not snapshot["prices"]
            and bool(fundamentals(snapshot)) and not technical(snapshot) and not valuation(snapshot)
            and not validate(snapshot)["errors"] and reconciliation["status"]=="mismatch"
            and conflict_receipt["datasets"]["prices"]["status"]=="conflicting" and not retry["candidate_ids"])
    return {"status":"pass" if passed else "fail","synthetic":True,"snapshot_sha256":digest(snapshot),
            "acquisition":receipt,"conflict_acquisition":conflict_receipt,"reconciliation":reconciliation,
            "recovery":retry,"fundamental_analysis":"available_from_uncontested_filings",
            "conflicting_financial_analysis":"withheld","technical_analysis":"withheld",
            "market_valuation":"withheld","rating":"NO_RATING","scope":"Offline injected faults only; no live provider or host acceptance."}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--out",required=True);a=p.parse_args()
    try:
        result=exercise()
        with Path(a.out).open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
        return 0 if result["status"]=="pass" else 2
    except (ValueError,KeyError,TypeError,OSError):return 2
if __name__=="__main__":raise SystemExit(main())
