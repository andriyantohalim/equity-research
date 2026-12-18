"""Reproducible conditional FCFF sensitivity simulation, not a price forecast."""
import random
from advanced_common import inputs, output, finite, quantiles

FIELDS={"draws":"integer","seed":"integer"}
for k in ("wacc","growth","scale"):
    for p in ("low","mode","high"):
        FIELDS[k+"_"+p]="signed"


def calculate(d):
    x=inputs(d,"monte_carlo",FIELDS,("base_fcff_sensitivity",),("operating",),kind="assumption",max_rows=1)
    note="Independent triangular assumptions for WACC, terminal growth and common FCFF scale. Quantiles are conditional on supplied ranges, not probabilities of actual returns or targets. No automatic rating."
    if x is None:
        return output(x,[],note)
    r=x["rows"][0]
    if any(r.get(k) is None for k in FIELDS) or not 100<=r["draws"]<=10000:
        raise ValueError("complete assumption ranges and 100–10000 draws required")
    base=[v for v in d.get("valuation",[]) if v.get("name")=="base"]
    if len(base)!=1:
        raise ValueError("one validated base FCFF scenario required")
    b=base[0]
    for key,lo,hi in (("wacc",.001,.5),("growth",-.5,.2),("scale",.01,5)):
        a,m,z=(r[key+"_"+p] for p in ("low","mode","high"))
        if not lo<=a<=m<=z<=hi:
            raise ValueError("invalid triangular range "+key)
    if r["wacc_low"]-r["growth_high"]<.015 or r["wacc_mode"]!=b["wacc"] or r["growth_mode"]!=b["growth"] or r["scale_mode"]!=1:
        raise ValueError("all spreads must exceed 1.5 points and modes match the base scenario")
    flows=b["fcff"]
    if not isinstance(flows,list) or not 1<=len(flows)<=30 or not all(finite(v) for v in flows) or flows[-1]<=0:
        raise ValueError("positive terminal FCFF and bounded finite forecast required")
    if not all(finite(b.get(k)) for k in ("cash","debt","shares")) or b["cash"]<0 or b["debt"]<0 or b["shares"]<=0 or not finite(b.get("other_equity_adjustments",0)):
        raise ValueError("invalid base equity bridge")
    rng=random.Random(r["seed"])
    def draw(k):
        return rng.triangular(r[k+"_low"],r[k+"_high"],r[k+"_mode"])
    values=[]
    for _ in range(r["draws"]):
        w,g,s=draw("wacc"),draw("growth"),draw("scale")
        pv=sum(v*s/(1+w)**i for i,v in enumerate(flows,1))
        tv=flows[-1]*s*(1+g)/(w-g)/(1+w)**len(flows)
        value=(pv+tv+b["cash"]-b["debt"]+b.get("other_equity_adjustments",0))/b["shares"]
        if not finite(value): raise ValueError("simulation produced nonfinite or excessive value")
        values.append(value)
    ids=sorted(set(r["source_ids"]+b["source_ids"]))
    return output(x,[{"date":r["date"],"draws":len(values),"seed":r["seed"],"conditional_per_share_quantiles":quantiles(values),"negative_equity_draws":sum(v<0 for v in values),"source_ids":ids}],note)
