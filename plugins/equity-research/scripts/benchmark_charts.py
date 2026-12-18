"""Benchmark-relative historical close changes on exact common observed dates."""
from collections import defaultdict
from datetime import date
from report_theme import NAVY,TEAL,SLATE

def validate(d):
    if "benchmark_prices" not in d:return []
    rows=d["benchmark_prices"]
    from schema_validator import validate_contract
    if validate_contract("inputs/benchmark-prices.schema.json",rows):
        return ["Invalid benchmark price schema"]
    known={s["id"] for s in d["sources"]};seen=set();errors=[]
    for r in rows:
        key=(r["benchmark_id"],r["date"])
        if key in seen or not set(r["source_ids"])<=known:
            errors.append("Duplicate benchmark date or unknown source")
        seen.add(key)
        if r["date"]>d["as_of"] or r["currency"]!=d["security"]["currency"] or r["price_basis"]!=d["price_basis"]:
            errors.append("Incomparable benchmark currency, basis or date")
    return errors

def aligned(d):
    if validate(d):raise ValueError("Invalid benchmark observations")
    subject={r["date"]:r for r in d["prices"]}
    groups=defaultdict(dict)
    for r in d.get("benchmark_prices",[]):
        groups[r["benchmark_id"]][r["date"]]=r
    candidates=sorted(groups,key=lambda k:(-len(set(groups[k])&set(subject)),k))
    chosen=[];dates=set(subject)
    for key in candidates:
        common=dates&set(groups[key])
        if len(common)>=20 and len(chosen)<3:
            chosen.append(key);dates=common
    if not chosen:return None
    dates=sorted(dates)[-252:]
    data={"Subject":[100*subject[t]["close"]/subject[dates[0]]["close"] for t in dates]}
    ids={subject[t]["source_id"] for t in dates}
    for key in chosen:
        data["Benchmark: "+key]=[100*groups[key][t]["close"]/groups[key][dates[0]]["close"] for t in dates]
        ids.update(s for t in dates for s in groups[key][t]["source_ids"])
    return dates,data,sorted(ids)

def chart_specs(d,plt,footer,label):
    output=aligned(d)
    if output is None:return
    days,values,ids=output
    def make():
        fig,ax=plt.subplots(figsize=(10,4.8))
        for (name,y),col in zip(values.items(),(TEAL,SLATE,NAVY,"#A16E32")):
            ax.plot([date.fromisoformat(t) for t in days],y,label=name,color=col,lw=2 if name=="Subject" else 1.25)
        ax.axhline(100,color="#D7E1E8",lw=.8)
        ax.set_ylabel("Indexed close (start = 100)");ax.legend(fontsize=8)
        ax.set_title(d["price_basis"]+" | "+str(len(days))+" common observed dates; no fill",loc="left")
        fig.suptitle(label(d)+" | Historical benchmark comparison")
        fig.autofmt_xdate();footer(fig,d,ids);return fig
    yield "price-benchmark.png",make
