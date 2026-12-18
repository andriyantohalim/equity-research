"""Transparent diagnostic flags; never a rating or a composite probability."""
from financial_distress import calculate as distress
from earnings_quality import calculate as quality
from fundamental_scorecard import calculate as scorecard
from financial_trends import calculate as trends
from financial_analytics import finite, run_cli

def evaluate(d,q,f,t):
    out=[]
    def flag(code,kind,value,refs,note):
        out.append({"code":code,"kind":kind,"value":value,"source_ids":refs,"note":note})
    z=d.get("altman",{})
    if z.get("classification") in ("distress","safe_zone"):
        flag("altman_zone","risk" if z["classification"]=="distress" else "strength",z["value"],z["source_ids"],"Historical model zone; not default probability")
    m=q.get("beneish",{})
    if m.get("classification")=="elevated_screening_concern":
        flag("beneish","risk",m["value"],m["source_ids"],"Investigate accounting signals; not evidence of fraud")
    s=f.get("piotroski",{})
    if finite(s.get("value")) and (s["value"]<=3 or s["value"]>=8):
        flag("piotroski","risk" if s["value"]<=3 else "strength",s["value"],s["source_ids"],"Directional fundamental strength")
    for k,kind,predicate in (("interest_coverage","risk",lambda x:x<1),("net_debt_ebitda","risk",lambda x:x>3)):
        if finite(d.get(k)) and predicate(d[k]):
            flag(k,kind,d[k],d["source_ids"],"Generic illustrative screen; verify sector context")
    if finite(t.get("fcf")) and t["fcf"]<0:
        flag("negative_fcf","risk",t["fcf"],t["source_ids"],"Investigate investment cycle and liquidity")
    return out

def calculate(snapshot):
    eligible=snapshot["security"].get("analytics_profile") in ("public_manufacturing","private_manufacturing","nonmanufacturing")
    a,b,c,t=[fn(snapshot)["periods"] for fn in (distress,quality,scorecard,trends)]
    latest=lambda xs:xs[-1] if xs else {}
    return {"as_of":snapshot["as_of"],"flags":evaluate(*map(latest,(a,b,c,t))) if eligible else [],
            "limitations":["No flags does not mean low risk. Missing, unsuitable or contradictory results must be disclosed separately. Thresholds are transparent heuristics, not universal sector cutoffs."]}
if __name__=="__main__":
    raise SystemExit(run_cli(calculate))
