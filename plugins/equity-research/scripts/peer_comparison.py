"""Peer percentile ranks on synchronized, explicitly supplied comparable snapshots."""
from financial_analytics import finite
from research import validate, fundamentals
from valuation_metrics import calculate as market
from fundamental_scorecard import calculate as score
from statistics import median

def metrics(snapshot):
    f=fundamentals(snapshot)
    s=score(snapshot)["periods"]
    latest=f[-1] if f else {}
    m=market(snapshot)["market"].get("multiples",{})
    return {"revenue_growth":latest.get("revenue_growth"),"operating_margin":latest.get("operating_margin"),
            "roic":latest.get("roic_approx"),"fcf_margin":latest.get("fcf_margin"),
            "pe":m.get("pe"),"ev_ebitda":m.get("ev_ebitda"),
            "piotroski":s[-1]["piotroski"]["value"] if s else None}

def rank(value,values,lower=False):
    xs=[x for x in values if finite(x)]
    if not finite(value) or len(xs)<3: return None
    wins=sum((x>value if lower else x<value) for x in xs)
    ties=sum(x==value for x in xs)
    return 100*(wins+.5*ties)/len(xs)

def calculate(subject,peers):
    if validate(subject)["errors"]: raise ValueError("Invalid subject")
    profile=subject["security"].get("analytics_profile","unknown")
    if profile not in ("public_manufacturing","private_manufacturing","nonmanufacturing"): raise ValueError("Unsupported or unknown peer profile")
    latest=lambda d: [x["period_end"] for x in d["financials"] if x["period_type"]=="annual"][-1:]
    ident=lambda d:(d["security"]["ticker"].upper(),d["security"]["exchange"].casefold())
    seen={ident(subject)}; accepted=[]; excluded=[]
    for peer in peers:
        key=ident(peer)
        if key in seen: raise ValueError("Duplicate peer")
        seen.add(key)
        if validate(peer)["errors"] or peer["as_of"]!=subject["as_of"] or peer["security"]["currency"]!=subject["security"]["currency"] or peer["security"].get("analytics_profile")!=profile or peer.get("synthetic",False)!=subject.get("synthetic",False) or not latest(subject) or latest(peer)!=latest(subject):
            excluded.append({"ticker":key[0],"reason":"Incompatible snapshot, period, currency or profile"});continue
        vals=metrics(peer)
        sm,pm=market(subject)["market"],market(peer)["market"]
        if not sm or not pm or any(sm[k]!=pm[k] for k in ("price_date","earnings_basis","earnings_period_end")):
            vals["pe"]=vals["ev_ebitda"]=None
        accepted.append({"ticker":key[0],"exchange":key[1],"metrics":vals,"sources":peer["sources"]})
    target=metrics(subject); comparisons={}
    for k,v in target.items():
        vals=[x["metrics"][k] for x in accepted if finite(x["metrics"][k])]
        comparisons[k]={"subject":v,"peer_count":len(vals),"median":median(vals) if len(vals)>=3 else None,
                        "percentile":rank(v,vals,k in ("pe","ev_ebitda"))}
    return {"as_of":subject["as_of"],"comparisons":comparisons,"peers":accepted,"excluded":excluded,
            "limitations":["Ranks are within supplied peers only; not industry-wide or intrinsic valuation. Independently justify business comparability, accounting basis and selection bias. Lower multiple is not necessarily better."]}
def main():
    import argparse
    from research import read,write
    from audit import reject_overwrite
    p=argparse.ArgumentParser();p.add_argument("--subject",required=True);p.add_argument("--peers",nargs="+",required=True);p.add_argument("--out",required=True);a=p.parse_args()
    try:
        reject_overwrite(a.out,a.subject,*a.peers);write(a.out,calculate(read(a.subject),[read(x) for x in a.peers]));return 0
    except (ValueError,TypeError,KeyError,AttributeError,OSError,OverflowError):
        print("Peer comparison blocked");return 2
if __name__=="__main__": raise SystemExit(main())
