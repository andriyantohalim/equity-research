"""Snapshot-bound metric provenance and differential reconciliation sidecar."""
import argparse
import json
from pathlib import Path
from research import METRICS,validate
from guardrail_engine import digest
from source_reconciliation import compare
from acquisition_qualification import reconcile,market
from security_guard import read_json,scan

def provenance(snapshot,basis,market_metadata,expected_sessions,*,rounding_unit,target=252,warmup=199,reference=None):
    if validate(snapshot)["errors"] or scan(snapshot):
        raise ValueError("Invalid or unsafe snapshot")
    accounting=reconcile(snapshot,basis,rounding_unit=rounding_unit)
    prices=market(snapshot,market_metadata,expected_sessions,target=target,warmup=warmup)
    sources={s["id"]:s for s in snapshot["sources"]}
    metrics=[]
    for row in snapshot["financials"]:
        for key in METRICS:
            if key not in row or row[key] is None:
                status="missing"
            else:
                status="observed"
            metrics.append({"period_type":row["period_type"],"period_end":row["period_end"],
                            "available_on":row["available_on"],"metric":key,"status":status,
                            "source_id":row["source_id"] if status=="observed" else None,
                            "unit":"fraction" if key=="tax_rate" else "shares" if key in ("diluted_shares","shares_issued") else "currency_per_share" if key=="eps" else "base_currency" if key!="gnp_price_index_1968" else "index"})
    differential=compare(reference,snapshot) if reference is not None else None
    conflict=accounting["status"]=="mismatch" or (differential is not None and differential["status"]=="mismatch")
    return {"version":1,"snapshot_sha256":digest(snapshot),"sources":sources,
            "financial_metrics":metrics,"price_sources":sorted({r["source_id"] for r in snapshot["prices"]}),
            "accounting":accounting,"market":prices,"differential":differential,
            "status":"conflicting" if conflict else "partial" if accounting["status"]!="structural_pass" or prices["status"]!="qualification_candidate" or differential is None or differential["status"]!="consistent" else "structural_candidate",
            "verification":"not_independently_verified","rating":"NO_RATING"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("input","basis","market","sessions","out"):p.add_argument("--"+name,required=True)
    p.add_argument("--reference")
    p.add_argument("--rounding-unit",required=True,type=float)
    p.add_argument("--target",type=int,default=252)
    p.add_argument("--warmup",type=int,default=199)
    a=p.parse_args()
    try:
        result=provenance(read_json(a.input),read_json(a.basis),read_json(a.market),read_json(a.sessions),rounding_unit=a.rounding_unit,target=a.target,warmup=a.warmup,reference=read_json(a.reference) if a.reference else None)
        with Path(a.out).open("x",encoding="utf-8") as f:json.dump(result,f,indent=2,allow_nan=False)
        return 2 if result["status"]=="conflicting" else 0
    except (ValueError,KeyError,TypeError,OSError,AttributeError):
        print("Acquisition provenance blocked")
        return 2
if __name__=="__main__":raise SystemExit(main())
