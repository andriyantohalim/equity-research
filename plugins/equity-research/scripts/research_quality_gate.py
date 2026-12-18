"""Selected-scope coverage and numerical/source evidence gate for qualified reports."""
from research import validate,finite,date
from financial_consistency import check
from listing_reconciliation import reconcile
from primary_evidence import assess
from security_guard import scan
from guardrail_engine import digest
from report_model import section_id

def quality(snapshot,request,evidence=None):
    if validate(snapshot)["errors"] or scan(snapshot):raise ValueError("Invalid or unsafe snapshot")
    features=set(request["features"])
    blockers=[];gaps=[]
    annual=[r for r in snapshot["financials"] if r["period_type"]=="annual"]
    prices=snapshot["prices"]
    if not annual or not any(finite(r.get("revenue")) for r in annual):blockers.append("No supported annual fundamentals")
    if len(annual)<5:gaps.append("Fewer than five annual periods")
    if "technical" in features:
        if len(prices)<451:blockers.append("Technical scope requires 252 sessions plus 199 warm-up sessions")
        if prices and (date(snapshot["as_of"])-date(prices[-1]["date"])).days>7:blockers.append("Latest price stale")
    if "conditional_valuation" in features and not any(r["name"].lower()=="base" for r in snapshot.get("valuation",[])):
        blockers.append("Base conditional valuation unavailable")
    if "scenarios" in features and not {"bear","base","bull"}<={r["name"].lower() for r in snapshot.get("valuation",[])}:
        blockers.append("Three distinct scenario inputs required")
    if "balanced_thesis" in features:
        t=snapshot.get("investment_thesis",{})
        known={s["id"] for s in snapshot["sources"]}
        for k in ("thesis","counter_thesis","confidence_rationale"):
            if not isinstance(t.get(k),str) or not t[k].strip():blockers.append("Missing "+k)
        for k in ("bullish_considerations","bearish_considerations"):
            rows=t.get(k)
            if not isinstance(rows,list) or not rows or any(not isinstance(r,dict) or not isinstance(r.get("text"),str) or not r["text"].strip() or not isinstance(r.get("source_ids"),list) or not r["source_ids"] or not set(r["source_ids"])<=known for r in rows):
                blockers.append("Missing sourced "+k)
    if "monte_carlo" in features:blockers.append("Monte Carlo scoped artifact not supported by this delivery path")
    section_ids={section_id(s) for s in snapshot.get("sections",[]) if s.get("claims")}
    for feature,key in (("industry","industry"),("competitive","competitive"),("financial_health","financial_health")):
        if feature in features and key not in section_ids:gaps.append("Missing sourced "+feature+" narrative")
    consistency=listing=primary=None
    if evidence is None:
        gaps.append("No declared numeric claim, listing or primary-source sidecar")
        if not snapshot.get("synthetic",False):blockers.append("Explicit evidence bundle required for non-synthetic engine reports")
    else:
        if not isinstance(evidence,dict) or set(evidence)!={"claims","listing_type","listing","primary"} or scan(evidence):raise ValueError("Invalid evidence bundle")
        consistency=check(snapshot,evidence["claims"])
        if consistency["status"]=="blocked":blockers.append("Numerical claims disagree with canonical data")
        elif consistency["status"]!="consistent":gaps.append("Numerical claim verification incomplete")
        if evidence["listing_type"] not in ("common_share","depositary_receipt","unknown"):raise ValueError("Declare listing type")
        if evidence["listing"] is not None:
            listing=reconcile(snapshot,evidence["listing"])
            if listing["status"]=="blocked":blockers.append("Listing, FX or earnings basis mismatch")
            elif listing["status"]!="consistent":gaps.append("Listing reconciliation incomplete")
        elif evidence["listing_type"]!="common_share":blockers.append("Depositary receipt or unresolved listing needs reconciliation")
        if evidence["primary"] is not None:
            primary=assess(snapshot,evidence["primary"])
            if primary["status"]=="conflicting":blockers.append("Conflicting primary/reference evidence")
            elif primary["status"]!="structural_candidate":gaps.append("Primary/reference evidence incomplete")
        else:gaps.append("Primary/reference evidence unavailable")
    return {"status":"blocked" if blockers else "partial" if gaps else "structural_candidate",
            "snapshot_sha256":digest(snapshot),"evidence_sha256":digest(evidence),"blockers":blockers,"gaps":gaps,
            "numeric_consistency":consistency,"listing_reconciliation":listing,"primary_evidence":primary,
            "independent_review":"not_established","rating":"NO_RATING"}
