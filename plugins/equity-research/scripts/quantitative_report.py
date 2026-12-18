"""Derived quantitative diagnostics from the same validated report snapshot."""
from financial_distress import calculate as distress
from earnings_quality import calculate as quality
from fundamental_scorecard import calculate as scorecard
from financial_trends import calculate as trends
from risk_reward import evaluate

def calculate(snapshot):
    out={k:fn(snapshot) for k,fn in (("distress",distress),("earnings_quality",quality),("scorecard",scorecard),("trends",trends))}
    def latest(k):
        rows=out[k]["periods"]
        return rows[-1] if rows else {}
    out["risk_reward"]={"flags":evaluate(latest("distress"),latest("earnings_quality"),latest("scorecard"),latest("trends")) if snapshot["security"].get("analytics_profile") in ("public_manufacturing","private_manufacturing","nonmanufacturing") else []}
    return out

def report_sections(data, canonical_health=False):
    def n(x):
        return "Unavailable" if x is None else format(x,".6g")
    def refs(row):
        return " | sources: "+(", ".join(row.get("source_ids",[])) or "unavailable")
    def model(row,key):
        m=row.get(key,{})
        return key+" "+n(m.get("value"))+" ("+str(m.get("classification") or m.get("status") or "unavailable")+")"
    out=[]
    s=data["scorecard"]["periods"] if not canonical_health else []
    out.append(("Fundamental Scorecard",[
        r["period_end"]+": Piotroski "+n(r["piotroski"]["value"])+"/9; "+str(r["piotroski"]["known"])+"/9 checks known; "+
        "; ".join(k+" "+n(v["score"])+"/100" for k,v in r["dimensions"].items())+refs(r) for r in s
    ]+["Directional diagnostic dimensions, not a composite investment rating."] if s else ["Not applicable or unavailable; no supported corporate profile or annual data."]))
    if canonical_health:
        out.pop()  # Canonical financial health owns the overlapping scorecard.
    out.append(("Financial Distress and Bankruptcy Risk",[
        r["period_end"]+": "+("" if canonical_health else model(r,"altman")+"; ")+model(r,"ohlson")+"; Ohlson model-implied probability (decimal, uncalibrated) "+n(r.get("ohlson",{}).get("model_implied_probability"))+"; "+model(r,"zmijewski")+"; interest coverage "+n(r.get("interest_coverage"))+"; net debt/EBITDA "+n(r.get("net_debt_ebitda"))+refs(r)
        for r in data["distress"]["periods"]]+data["distress"]["limitations"]))
    out.append(("Earnings Quality and Accounting Risk",[
        r["period_end"]+": "+("" if canonical_health else model(r,"beneish")+"; ")+"cash-flow accrual ratio "+n(r.get("cash_flow_accrual_ratio"))+"; Sloan balance-sheet accrual ratio "+n(r.get("sloan_balance_sheet_accrual_ratio"))+refs(r)
        for r in data["earnings_quality"]["periods"]]+data["earnings_quality"]["limitations"]))
    out.append(("Historical Financial Trends",[
        r["period_end"]+": revenue "+n(r.get("revenue"))+"; net income "+n(r.get("net_income"))+"; operating margin "+n(r.get("operating_margin"))+"; FCF "+n(r.get("fcf"))+"; approximate ROIC "+n(r.get("roic_approx"))+refs(r)
        for r in data["trends"]["periods"]]+[years+"-year CAGR (decimal): "+", ".join(k+" "+n(v) for k,v in values.items()) for years,values in data["trends"]["cagr"].items()]+data["trends"]["limitations"]))
    out.append(("Quantitative Risk and Strength Flags",[
        f["kind"]+": "+f["code"]+" "+n(f["value"])+". "+f["note"]+refs(f) for f in data["risk_reward"]["flags"] if not canonical_health or f["code"] not in ("altman_zone","beneish","piotroski")
    ] or ["No computed flags; this does not establish low risk. See model coverage."]))
    return out
