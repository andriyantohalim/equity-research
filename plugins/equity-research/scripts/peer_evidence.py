"""Measure comparable groups and plan missing industry evidence without inventing peers."""
from research import validate
from competitive_metrics import calculate
from guardrail_engine import digest
from peer_selection import identity

DRIVERS=("demand","capacity","pricing","technology","regulation","customer_concentration")
def assess(snapshot,industry_evidence):
    if validate(snapshot)["errors"]:raise ValueError("Invalid snapshot")
    known={s["id"] for s in snapshot["sources"]}
    if set(industry_evidence)-set(DRIVERS):raise ValueError("Unknown industry driver")
    missing=[]
    for driver in DRIVERS:
        row=industry_evidence.get(driver)
        if row is None:missing.append(driver);continue
        if set(row)!={"status","source_ids","note"} or row["status"] not in ("quantitative","qualitative","not_material","missing"):raise ValueError("Invalid industry evidence")
        if row["status"]!="missing" and (not row["source_ids"] or not set(row["source_ids"])<=known or not isinstance(row["note"],str) or not row["note"].strip()):
            raise ValueError("Source-linked industry evidence required")
        if row["status"]=="missing":missing.append(driver)
    data=calculate(snapshot)
    groups=[{"metric":g["metric"],"period_end":g["period_end"],"basis":g["basis"],"currency":g["currency"],"scope":g["scope"],"peer_count":g["peer_count"],
             "comparable":g["statistics"] is not None and g["subject_value"] is not None} for g in data["groups"]]
    roles={}
    for peer in data["peers"]:roles.setdefault(peer["relationship"],[]).append(list(identity(peer)))
    return {"snapshot_sha256":digest(snapshot),"peer_groups":groups,"peer_roles":roles,
            "missing_industry_drivers":missing,"status":"coverage_candidate" if any(g["comparable"] for g in groups) and not missing else "partial",
            "limitations":"No FX inference, incompatible period mixing or independent source certification."}
