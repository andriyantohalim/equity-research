"""Quarantine conflicting financial candidates before analysis; no averaging or source splicing."""
from copy import deepcopy
from research import METRICS,validate
from source_reconciliation import compare
from availability import record
from guardrail_engine import digest

def quarantine(reference,candidate):
    # Compare only normalized, compatible snapshots. No assumptions about source independence.
    comparison=compare(reference,candidate)
    key=lambda r:(r["period_type"],r["period_end"])
    other={key(row):row for row in candidate["financials"]}
    out={k:deepcopy(reference[k]) for k in ("security","as_of","sources","financials","prices","price_basis") if k in reference}
    for k in ("schema_version","synthetic"): 
        if k in reference:out[k]=reference[k]
    gaps=deepcopy(reference.get("data_availability",{}))
    gaps.setdefault("datasets",{});gaps.setdefault("metric_gaps",{})
    conflicts=[]
    for i,row in enumerate(out["financials"]):
        alt=other.get(key(row))
        if alt is None:continue
        for metric in METRICS:
            a,b=row.get(metric),alt.get(metric)
            if a is not None and b is not None and a!=b:
                pointer=f"/financials/{i}/{metric}"
                conflicts.append({"pointer":pointer,"reference":a,"candidate":b,
                                  "reference_source":row["source_id"],"candidate_source":alt["source_id"]})
                row[metric]=None
                gaps["metric_gaps"][pointer]=record("conflicting","Unresolved normalized source discrepancy")
    if conflicts:
        gaps["datasets"]["financials"]=record("partial","Conflicting metrics quarantined")
    out["data_availability"]=gaps
    if validate(out)["errors"]:raise ValueError("Quarantined snapshot invalid")
    return out,{"snapshot_sha256":digest(out),"reference_sha256":digest(reference),"candidate_sha256":digest(candidate),
                "conflicts":conflicts,"comparison":comparison,"status":"partial" if conflicts else "no_numeric_conflicts",
                "verification":"not_independently_verified","limitations":"Other differences require separate review; no dependent claims or valuations copied."}
