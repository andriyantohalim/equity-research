"""Point-in-time discovery over observed filing and share-count candidates."""
from research import date,validate
from guardrail_engine import digest

def latest_filing(snapshot,candidates,*,period_end,kind):
    if validate(snapshot)["errors"]:raise ValueError("Invalid snapshot")
    known={s["id"] for s in snapshot["sources"]}
    eligible=[]
    for row in candidates:
        if set(row)!={"period_end","published_on","kind","source_id","issuer","status"}:raise ValueError("Invalid filing descriptor")
        if row["issuer"]!=snapshot["security"]["issuer"] or row["source_id"] not in known:raise ValueError("Incompatible filing evidence")
        if row["status"] not in ("observed","unavailable"):raise ValueError("Unknown filing state")
        if date(row["period_end"])>date(row["published_on"]):raise ValueError("Invalid publication chronology")
        if row["status"]=="observed" and row["period_end"]==period_end and row["kind"]==kind and date(row["published_on"])<=date(snapshot["as_of"]):
            eligible.append(row)
    return {"selected":max(eligible,key=lambda r:r["published_on"]) if eligible else None,
            "scope":"Selection among caller-observed candidates, not exhaustive filing discovery."}

def valuation_requirements(snapshot):
    if validate(snapshot)["errors"]:raise ValueError("Invalid snapshot")
    scenarios={r["name"].lower() for r in snapshot.get("valuation",[])}
    market=snapshot.get("market_valuation")
    return {"snapshot_sha256":digest(snapshot),"conditional_dcf":{"missing_scenarios":sorted({"bear","base","bull"}-scenarios),
            "needs_current_price":False,"required":["sourced FCFF assumptions","WACC and terminal growth","dated cash/debt/equity bridge","appropriate share denominator"]},
            "market_relative":{"available_candidate":bool(market),"required":["verified recent raw close","dated actual common shares outstanding","compatible EV bridge and earnings basis"]},
            "filing_discovery":["issuer investor-relations archive","applicable regulator or exchange disclosure archive","publication date before cutoff"],
            "rating":"NO_RATING"}
