"""Reported external segment revenue. No assumption that supplied rows exhaust totals."""
from report_charts import currency_scale
from report_theme import NAVY,TEAL

def validate(d):
    if "business_segments" not in d:return []
    rows=d["business_segments"]
    from schema_validator import validate_contract
    if validate_contract("inputs/business-segments.schema.json",rows):
        return ["Invalid segment schema"]
    ids=set();keys=set();known={r["id"] for r in d["sources"]};errors=[]
    for r in rows:
        key=(r["dimension"],r["period_type"],r["period_end"],r["segment"])
        if r["id"] in ids or key in keys or not set(r["source_ids"])<=known:
            errors.append("Duplicate segment or unknown source")
        ids.add(r["id"]);keys.add(key)
        if not r["period_end"]<=r["available_on"]<=d["as_of"] or r["currency"]!=d["security"]["currency"]:
            errors.append("Invalid segment period or currency")
    return errors

def groups(d):
    if validate(d):raise ValueError("Invalid business segment observations")
    output={}
    for r in d.get("business_segments",[]):
        output.setdefault((r["dimension"],r["period_type"],r["period_end"]),[]).append(r)
    return output

def chart_specs(d,plt,footer,label):
    data=groups(d)
    for dimension in ("business","geography"):
        keys=[k for k,v in data.items() if k[0]==dimension and len(v)>=2]
        if not keys:continue
        key=max(keys,key=lambda k:(k[1]=="annual",k[2]))
        rows=sorted(data[key],key=lambda r:r["revenue"])
        def make(rows=rows,key=key,dimension=dimension):
            fig,ax=plt.subplots(figsize=(9,min(10,max(4,len(rows)*.4))))
            scale,suffix=currency_scale([r["revenue"] for r in rows])
            bars=ax.barh([r["segment"] for r in rows],[r["revenue"]/scale for r in rows],color=TEAL)
            ax.bar_label(bars,fmt="%.3g",padding=3,fontsize=8)
            ax.margins(x=.18)
            ax.set_xlabel(d["security"]["currency"]+" "+suffix)
            ax.set_title(key[1]+" | "+key[2]+" | supplied segments only",loc="left")
            fig.suptitle(label(d)+" | Reported external revenue by "+dimension,color=NAVY)
            footer(fig,d,[s for r in rows for s in r["source_ids"]])
            return fig
        yield "business-"+dimension+"-revenue.png",make
