"""Peer benchmark statistics and conditional implied FCFF growth. No rating."""
import math
from statistics import median
from valuation_metrics import calculate

def peer_benchmark(subject,peers,method):
    from research import validate
    if method not in ("pe","ev_ebitda","ev_sales","pb","p_fcf","ps"):
        raise ValueError("Unsupported comparable multiple")
    if validate(subject)["errors"]:
        raise ValueError("Invalid subject")
    market=calculate(subject)["market"]
    if not market:
        raise ValueError("Subject market valuation missing")
    used=[]
    excluded=[]
    seen={(subject["security"]["ticker"].upper(),subject["security"]["exchange"].casefold())}
    for peer in peers:
        ident=(peer["security"]["ticker"].upper(),peer["security"]["exchange"].casefold())
        if ident in seen:
            raise ValueError("Duplicate subject/peer")
        seen.add(ident)
        if validate(peer)["errors"] or peer.get("synthetic")!=subject.get("synthetic"):
            excluded.append({"ticker":ident[0],"reason":"Invalid or incompatible snapshot"})
            continue
        m=calculate(peer)["market"]
        if not m or peer["as_of"]!=subject["as_of"] or any(m[k]!=market[k] for k in ("price_date","earnings_basis","currency","earnings_period_end")):
            excluded.append({"ticker":ident[0],"reason":"Incompatible session, currency or earnings period"})
            continue
        value=m["multiples"].get(method)
        if value is None or not math.isfinite(value) or value<=0:
            excluded.append({"ticker":ident[0],"reason":"Multiple not meaningful"})
            continue
        used.append({"ticker":ident[0],"exchange":ident[1],"multiple":value,"source_ids":m["source_ids"],
                     "sources":[s for s in peer["sources"] if s["id"] in m["source_ids"]]})
    if len(used)<3:
        return {"status":"insufficient","method":method,"peers":used,"excluded":excluded,"median":None}
    vals=[x["multiple"] for x in used]
    return {"status":"exploratory","method":method,"peers":used,"excluded":excluded,"median":median(vals),"min":min(vals),"max":max(vals),
            "limitations":["Same period/currency filter is conservative; business comparability, accounting and peer selection require review.",
            "Median is descriptive, not automatically a fair multiple. Import sources into a new reviewed snapshot before using it."]}

def implied_growth(start_fcff,years,wacc,terminal_growth,target_ev,low=-.9,high=2.0):
    """Solve constant explicit-period FCFF growth holding WACC and terminal growth fixed."""
    vals=(start_fcff,wacc,terminal_growth,target_ev,low,high)
    if any(type(x) not in (int,float) or not math.isfinite(x) for x in vals) or type(years)!=int or not 1<=years<=10 or not start_fcff>0 or not target_ev>0 or not 0<wacc<1 or not -1<terminal_growth<wacc or not -1<low<high<=3:
        raise ValueError("Unsupported reverse DCF assumptions")
    def ev(g):
        flows=[start_fcff*(1+g)**i for i in range(1,years+1)]
        return sum(x/(1+wacc)**i for i,x in enumerate(flows,1))+flows[-1]*(1+terminal_growth)/(wacc-terminal_growth)/(1+wacc)**years
    if not ev(low)<=target_ev<=ev(high):
        return None
    for _ in range(100):
        mid=(low+high)/2
        if ev(mid)<target_ev: low=mid
        else: high=mid
    return (low+high)/2

def main():
    import argparse
    from research import read
    from pathlib import Path
    from audit import reject_overwrite
    from guardrail_engine import canonical
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--subject",required=True)
    p.add_argument("--peers",nargs="+",required=True)
    p.add_argument("--method",required=True)
    p.add_argument("--out",required=True)
    a=p.parse_args()
    try:
        reject_overwrite(a.out,a.subject,*a.peers)
        result=peer_benchmark(read(a.subject),[read(x) for x in a.peers],a.method)
        target=Path(a.out)
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as f: f.write(canonical(result))
        return 0 if result["status"]=="exploratory" else 2
    except (ValueError,KeyError,TypeError,AttributeError,OSError,OverflowError):
        print("Comparable valuation blocked")
        return 2

if __name__=="__main__":
    raise SystemExit(main())
