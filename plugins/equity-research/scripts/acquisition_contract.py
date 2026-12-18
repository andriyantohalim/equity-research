"""Versioned accounting-basis sidecar, preserving compatibility with canonical v2."""
from research import validate, date
from guardrail_engine import digest

def bind(snapshot, basis):
    if validate(snapshot)["errors"]:
        raise ValueError("Invalid canonical snapshot")
    if set(basis)!={"accounting_standard","scope","reporting_currency","unit","periods","source_ids"}:
        raise ValueError("Exact accounting basis contract required")
    if basis["accounting_standard"] not in ("US_GAAP","IFRS","EU_IFRS","other","unknown"):
        raise ValueError("Unsupported accounting standard")
    if basis["scope"] not in ("consolidated","unknown") or basis["unit"]!="base":
        raise ValueError("Only consolidated normalized base-unit inputs supported")
    if basis["reporting_currency"]!=snapshot["security"]["currency"]:
        raise ValueError("Different reporting/trading currency requires separate normalization; not supported")
    known={s["id"] for s in snapshot["sources"]}
    if not basis["source_ids"] or not set(basis["source_ids"])<=known:
        raise ValueError("Accounting basis needs source references")
    periods=basis["periods"]
    if len(periods)!=len(snapshot["financials"]):
        raise ValueError("One accounting period per row required")
    gaps=[]
    for i,(meta,row) in enumerate(zip(periods,snapshot["financials"])):
        if set(meta)!={"period_start","period_end","period_type","flow_basis"} or any(meta[k]!=row[k] for k in ("period_end","period_type")):
            raise ValueError("Period metadata mismatch")
        if meta["flow_basis"] not in ("standalone","unknown"):
            raise ValueError("Cumulative flows must not be labeled standalone")
        if meta["period_start"] is None or meta["flow_basis"]=="unknown":
            gaps.append(i)
        elif not date(meta["period_start"])<=date(meta["period_end"]):
            raise ValueError("Invalid fiscal interval")
    return {"version":1,"snapshot_sha256":digest(snapshot),"basis":basis,
            "status":"partial" if gaps or basis["accounting_standard"]=="unknown" or basis["scope"]=="unknown" else "structural_pass",
            "period_metadata_gaps":gaps,"verification":"not_independently_verified",
            "limitations":"Canonical amounts are base currency/share units; IFRS and GAAP definitions still require metric-specific evidence."}
