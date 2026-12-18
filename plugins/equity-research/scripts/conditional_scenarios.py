"""Build three source-linked conditional DCF scenarios without requiring a market quote."""
from copy import deepcopy
from research import validate,valuation,date,finite
from forecasting import fcff_forecast
from guardrail_engine import digest
from regulatory_guard import check_tree
from security_guard import scan

def build(snapshot,assumptions):
    if validate(snapshot)["errors"] or scan(assumptions):raise ValueError("Invalid inputs")
    if set(assumptions)!={"as_of","currency","bridge","scenarios"} or assumptions["as_of"]!=snapshot["as_of"] or assumptions["currency"]!=snapshot["security"]["currency"]:
        raise ValueError("Assumption scope mismatch")
    known={s["id"] for s in snapshot["sources"]}
    bridge=assumptions["bridge"]
    if set(bridge)!={"cash","debt","shares","other_equity_adjustments","balance_date","shares_date","available_on","source_ids","basis_note"}:
        raise ValueError("Explicit dated equity bridge required")
    def refs(r):
        if not isinstance(r["source_ids"],list) or not r["source_ids"] or not set(r["source_ids"])<=known:raise ValueError("Known source IDs required")
    refs(bridge)
    if not isinstance(bridge["basis_note"],str) or not bridge["basis_note"].strip():raise ValueError("Share and balance basis required")
    for k in ("balance_date","shares_date"):
        if not date(bridge[k])<=date(bridge["available_on"])<=date(snapshot["as_of"]):raise ValueError("Future bridge")
    if any(not finite(bridge[k]) for k in ("cash","debt","shares","other_equity_adjustments")) or min(bridge["cash"],bridge["debt"])<0 or bridge["shares"]<=0:raise ValueError("Invalid equity bridge")
    cases=assumptions["scenarios"]
    if set(cases)!={"bear","base","bull"}:raise ValueError("Exactly three scenarios required")
    rows=[];forecasts={}
    for name in ("bear","base","bull"):
        row=cases[name];refs(row)
        if set(row)!={"revenue","noncash_working_capital","years","wacc","growth","source_ids","rationale"} or not isinstance(row["rationale"],str) or not row["rationale"].strip():raise ValueError("Scenario assumptions incomplete")
        flows=fcff_forecast(row["revenue"],row["noncash_working_capital"],row["years"])
        forecasts[name]=flows
        rows.append({"name":name,"fcff":[x["fcff"] for x in flows],"wacc":row["wacc"],"growth":row["growth"],
                     **{k:bridge[k] for k in ("cash","debt","shares","other_equity_adjustments")},
                     "assumption_note":"Conditional assumptions: "+row["rationale"]+"; equity bridge: "+bridge["basis_note"],
                     "source_ids":sorted(set(row["source_ids"]+bridge["source_ids"]))})
    out=deepcopy(snapshot);out["valuation"]=rows
    # Review must bind the new snapshot, not the old calculation.
    out.pop("investment_thesis",None)
    out.pop("executive_summary",None)
    out.pop("sections",None)
    if "data_availability" in out:
        out["data_availability"].get("datasets",{}).pop("valuation",None)
    if validate(out)["errors"]:raise ValueError("Conditional snapshot invalid")
    check_tree(rows)
    return out,{"snapshot_sha256":digest(out),"assumptions_sha256":digest(assumptions),"forecasts":forecasts,"valuation":valuation(out),
                "rating":"NO_RATING","status":"conditional","verification":"not_independently_verified"}
