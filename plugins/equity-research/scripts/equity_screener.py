"""Screen a supplied universe, not a claim of comprehensive market coverage."""
from financial_analytics import finite
from peer_comparison import metrics
from research import validate
from operator import lt,le,gt,ge,eq
OPS={"lt":lt,"lte":le,"gt":gt,"gte":ge,"eq":eq}
KEYS={"revenue_growth","operating_margin","roic","fcf_margin","pe","ev_ebitda","piotroski"}
def screen(snapshots,filters,sort_by,descending=True):
    if sort_by not in KEYS or type(descending) is not bool or not isinstance(filters,list): raise ValueError("Invalid screen")
    for f in filters:
        if f.get("metric") not in KEYS or f.get("op") not in OPS or not finite(f.get("value")): raise ValueError("Invalid filter")
    accepted=[];excluded=[];seen=set();basis=None
    for d in snapshots:
        if validate(d)["errors"]: raise ValueError("Invalid universe snapshot")
        identity=(d["security"]["ticker"],d["security"]["exchange"])
        if identity in seen: raise ValueError("Duplicate security")
        seen.add(identity)
        b=(d["as_of"],d["security"]["currency"],d.get("synthetic",False))
        if basis is None: basis=b
        if b!=basis: raise ValueError("Incompatible universe basis")
        v=metrics(d)
        missing=[f["metric"] for f in filters if not finite(v.get(f["metric"]))]
        if missing or not finite(v.get(sort_by)):
            excluded.append({"security":identity,"reason":"missing metric","metrics":missing});continue
        if not all(OPS[f["op"]](v[f["metric"]],f["value"]) for f in filters):
            excluded.append({"security":identity,"reason":"filter not met"});continue
        accepted.append({"security":identity,"metrics":v,"sources":d["sources"]})
    accepted.sort(key=lambda x:x["metrics"][sort_by],reverse=descending)
    return {"universe_count":len(seen),"matches":accepted,"excluded":excluded,"sort_by":sort_by,
            "limitations":["Supplied universe only, no market completeness claim. No recommendation; confirm sector, reporting period and metric applicability before comparing. Missing values are not zero."]}
def main():
    import argparse
    from research import read,write
    from audit import reject_overwrite
    p=argparse.ArgumentParser();p.add_argument("--universe",nargs="+",required=True);p.add_argument("--filters",required=True);p.add_argument("--sort-by",required=True);p.add_argument("--ascending",action="store_true");p.add_argument("--out",required=True);a=p.parse_args()
    try:
        reject_overwrite(a.out,a.filters,*a.universe);write(a.out,screen([read(x) for x in a.universe],read(a.filters),a.sort_by,not a.ascending));return 0
    except (ValueError,TypeError,KeyError,AttributeError,OSError,OverflowError):
        print("Screen blocked");return 2
if __name__=="__main__": raise SystemExit(main())
