"""Conservative heuristic DCF eligibility, not a valuation model or predictive score."""
import math
from research import valuation

def valuation_guard(d,ledger,policy):
    rules=policy["valuation"]
    issues=[]
    classification=ledger.get("issuer_classification") if isinstance(ledger,dict) else None
    known={s["id"] for s in d["sources"]}
    if not isinstance(classification,dict) or classification.get("issuer_type") not in rules["allowed_issuer_types"] or not classification.get("source_ids") or not set(classification["source_ids"])<=known or not isinstance(classification.get("rationale"),str) or not classification["rationale"].strip():
        issues.append("Issuer classification or FCFF eligibility not established")
    rows=d.get("valuation",[])
    if len(rows)!=3 or {x["name"].strip().lower() for x in rows}!={"bear","base","bull"}:
        return issues+["Three distinct bear/base/bull scenarios required"]
    by_name={x["name"].strip().lower():x for x in rows}
    base=by_name["base"]
    for name,row in by_name.items():
        if not rules["min_wacc"]<=row["wacc"]<=rules["max_wacc"]:
            issues.append(name+" WACC outside conservative policy range")
        if row["growth"]>rules["max_growth"] or row["wacc"]-row["growth"]<rules["min_spread"]:
            issues.append(name+" terminal growth/spread outside conservative policy")
        if not rules["min_forecast_years"]<=len(row["fcff"])<=rules["max_forecast_years"] or row["fcff"][-1]<=0:
            issues.append(name+" forecast horizon or terminal cash flow unsuitable")
        if len(row["fcff"])!=len(base["fcff"]):
            issues.append(name+" forecast horizon differs from base")
        for k in ("cash","debt","shares","other_equity_adjustments"):
            if not math.isclose(row.get(k,0),base.get(k,0),rel_tol=1e-9,abs_tol=1e-9):
                issues.append(name+" equity bridge differs across scenarios: "+k)
    for row in valuation(d):
        share=row.get("terminal_value_share")
        if share is None or not math.isfinite(share) or not 0<=share<=rules["max_terminal_share"]:
            issues.append(row["name"]+" terminal value dominates or is invalid")
        if not math.isfinite(row["per_share"]) or row["per_share"]<0:
            issues.append(row["name"]+" invalid fair value")
    evidence=ledger.get("valuation_basis") if isinstance(ledger,dict) else None
    if not isinstance(evidence,dict) or not all(isinstance(evidence.get(k),str) and evidence[k].strip() for k in ("forecast_rationale","wacc_rationale","growth_rationale","equity_bridge_rationale","sensitivity_rationale")) or not evidence.get("source_ids") or not set(evidence["source_ids"])<=known:
        issues.append("Sourced valuation assumptions and sensitivity rationale missing")
    return issues
