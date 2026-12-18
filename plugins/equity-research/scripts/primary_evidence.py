"""Validate primary-source locators and a separately captured reference snapshot.

Provider kind and acquisition identifiers are caller-observed metadata, not
authentication. No network access or implicit provider permission is granted.
"""
from research import validate
from security_guard import scan
from metric_provenance import check
from source_reconciliation import compare
from guardrail_engine import digest

def assess(snapshot,evidence):
    if validate(snapshot)["errors"] or scan(snapshot):raise ValueError("Invalid snapshot")
    if not isinstance(evidence,dict) or set(evidence)!={"metric_records","source_inventory","reference","acquisition_id","reference_acquisition_id"}:
        raise ValueError("Explicit acquisition evidence required")
    if scan(evidence):raise ValueError("Unsafe evidence")
    inventory=evidence["source_inventory"]
    if not isinstance(inventory,list):raise ValueError("Source inventory required")
    known={s["id"] for s in snapshot["sources"]}
    sources={}
    for row in inventory:
        if set(row)!={"source_id","kind","origin","locator"} or row["source_id"] not in known or row["source_id"] in sources or row["kind"] not in ("primary_filing","primary_release","structured","secondary","user_supplied") or any(not isinstance(row[k],str) or not row[k].strip() for k in ("origin","locator")):
            raise ValueError("Invalid source declaration")
        sources[row["source_id"]]=row
    metric=check(snapshot,evidence["metric_records"])
    primary=[row["pointer"] for row in evidence["metric_records"] if sources.get(row["source_id"],{}).get("kind") in ("primary_filing","primary_release")]
    reference=evidence["reference"]
    a,b=evidence["acquisition_id"],evidence["reference_acquisition_id"]
    if not isinstance(a,str) or not a.strip():raise ValueError("Acquisition identifier required")
    comparison=None;distinct=False
    if reference is not None:
        if not isinstance(b,str) or not b.strip() or a==b:raise ValueError("Distinct recorded acquisition identifiers required")
        if scan(reference):raise ValueError("Unsafe reference")
        comparison=compare(reference,snapshot)
        # Distinct source URLs are necessary, not sufficient, for independence.
        distinct=not ({s["url"] for s in snapshot["sources"]}&{s["url"] for s in reference["sources"]})
    elif b is not None:raise ValueError("Reference identifier without reference")
    status="conflicting" if comparison and comparison["status"]=="mismatch" else "structural_candidate" if metric["status"]=="structural_pass" and len(primary)==metric["required"] and metric["required"]>0 and distinct and comparison and comparison["status"]=="consistent" else "partial"
    return {"status":status,"snapshot_sha256":digest(snapshot),"evidence_sha256":digest(evidence),
            "metric_provenance":metric,"primary_metric_count":len(primary),"distinct_source_urls":distinct,
            "comparison":comparison,"independent_review":"not_established",
            "scope":"Declared source categories, metric locators and differential arithmetic only; independent acquisition and source authenticity require external evidence."}
