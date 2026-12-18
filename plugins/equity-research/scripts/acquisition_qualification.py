"""Dependency-specific qualification of observed normalized data, not external certification."""
from datetime import timedelta
from math import isfinite
from research import validate,date
from acquisition_contract import bind
from guardrail_engine import digest

FLOWS=("revenue","gross_profit","operating_income","net_income","cfo","capex")

def reconcile(snapshot,basis,*,rounding_unit):
    contract=bind(snapshot,basis)
    if type(rounding_unit) not in (int,float) or not isfinite(rounding_unit) or rounding_unit<=0:
        raise ValueError("Positive source rounding unit required")
    rows=list(zip(snapshot["financials"],basis["periods"]))
    checks=[]
    def check(key,metric,values,signs):
        available=all(v is not None for v in values)
        residual=sum(v*s for v,s in zip(values,signs)) if available else None
        bound=len(values)*rounding_unit/2
        checks.append({"period_end":key,"metric":metric,"residual":residual,"rounding_bound":bound,
                       "status":"missing" if not available else "reconciled" if abs(residual)<=bound else "mismatch"})
    for row,meta in rows:
        check(row["period_end"],"balance_sheet",[row.get(k) for k in ("assets","liabilities","equity")],[1,-1,-1])
        if row["period_type"]!="annual" or meta["period_start"] is None or meta["flow_basis"]!="standalone":continue
        start,end=date(meta["period_start"]),date(meta["period_end"])
        q=sorted(((r,m) for r,m in rows if r["period_type"]=="quarter" and m["period_start"] is not None
                  and m["flow_basis"]=="standalone" and start<=date(m["period_start"])<=date(m["period_end"])<=end),key=lambda x:x[0]["period_end"])
        if len(q)!=4 or date(q[0][1]["period_start"])!=start or date(q[-1][1]["period_end"])!=end or any(date(b[1]["period_start"])!=date(a[1]["period_end"])+timedelta(days=1) for a,b in zip(q,q[1:])):
            continue
        for metric in FLOWS:check(row["period_end"],metric,[row.get(metric),*[r.get(metric) for r,_ in q]],[1,-1,-1,-1,-1])
    return {"snapshot_sha256":digest(snapshot),"checks":checks,
            "status":"mismatch" if any(x["status"]=="mismatch" for x in checks) else "partial" if not checks or contract["status"]=="partial" or any(x["status"]=="missing" for x in checks) else "structural_pass",
            "verification":"not_independently_verified"}

def market(snapshot,metadata,expected_sessions,*,target=252,warmup=0):
    if validate(snapshot)["errors"]:raise ValueError("Invalid snapshot")
    if type(target) is not int or type(warmup) is not int or target<=0 or warmup<0:raise ValueError("Invalid coverage target")
    known={s["id"] for s in snapshot["sources"]}
    if set(metadata)!={"price_basis","volume_convention","session_scope","exchange_timezone","source_ids","calendar_source_ids"}:
        raise ValueError("Exact metadata required")
    if not set(metadata["source_ids"]+metadata["calendar_source_ids"])<=known:raise ValueError("Unknown source IDs")
    if expected_sessions!=sorted(set(expected_sessions)) or any(date(x)>date(snapshot["as_of"]) for x in expected_sessions):raise ValueError("Invalid expected sessions")
    dates=[r["date"] for r in snapshot["prices"]]
    needed=target+warmup;expected=expected_sessions[-needed:]
    gaps=[]
    if metadata["price_basis"]!=snapshot["price_basis"]:gaps.append("Price basis not established")
    if metadata["volume_convention"] not in ("raw_shares","split_adjusted_shares"):gaps.append("Volume convention not established")
    if metadata["session_scope"]!="regular" or not metadata["exchange_timezone"]:gaps.append("Session metadata missing")
    if not metadata["source_ids"] or not metadata["calendar_source_ids"]:gaps.append("Missing basis or calendar evidence")
    if len(expected)<needed or dates[-needed:]!=expected:gaps.append("Incomplete or mismatched session coverage")
    if not set(r["source_id"] for r in snapshot["prices"])<=set(metadata["source_ids"]):gaps.append("Missing price-series evidence")
    return {"snapshot_sha256":digest(snapshot),"status":"partial" if gaps else "qualification_candidate",
            "required_sessions":needed,"observed_sessions":len(dates),"missing_sessions":sorted(set(expected)-set(dates)),
            "gaps":gaps,"verification":"not_independently_verified"}
