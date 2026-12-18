"""Point-in-time reported earnings against comparable pre-release consensus."""
from numeric_guard import bounded
from report_charts import currency_scale
from report_theme import NAVY,SLATE

def validate(d):
    if "earnings_consensus" not in d:return []
    rows=d["earnings_consensus"]
    from schema_validator import validate_contract
    issues=validate_contract("inputs/earnings-consensus.schema.json",rows)
    if issues:return ["Invalid earnings consensus schema"]
    known={r["id"] for r in d["sources"]}
    seen=set();ids=set();errors=[]
    for r in rows:
        key=(r["metric"],r["period_end"],r["basis"])
        if key in seen or r["id"] in ids or not set(r["source_ids"])<=known:
            errors.append("Duplicate earnings consensus or unknown source")
        seen.add(key);ids.add(r["id"])
        if not (r["consensus_on"]<r["released_on"]<=d["as_of"] and r["period_end"]<=r["released_on"]):
            errors.append("Invalid earnings consensus chronology")
        if r["currency"]!=d["security"]["currency"] or not all(bounded(r[k]) for k in ("actual","consensus")):
            errors.append("Invalid earnings consensus currency or values")
    return errors

def groups(d):
    errors=validate(d)
    if errors:raise ValueError("; ".join(errors))
    out={}
    for r in d.get("earnings_consensus",[]):
        out.setdefault((r["metric"],r["basis"]),[]).append(r)
    return {k:sorted(v,key=lambda r:r["period_end"])[-8:] for k,v in out.items()}

def chart_specs(d,plt,footer,label):
    for metric in ("eps","revenue"):
        candidates=[(basis,rows) for (m,basis),rows in groups(d).items() if m==metric]
        if not candidates:continue
        basis,rows=max(candidates,key=lambda x:(len(x[1]),x[1][-1]["period_end"],x[0]))
        def make(rows=rows,basis=basis,metric=metric):
            fig,ax=plt.subplots(figsize=(9,4.5))
            values=[r[k] for r in rows for k in ("actual","consensus")]
            scale,suffix=currency_scale(values) if metric=="revenue" else (1,"/share")
            for offset,key,col in ((-.18,"actual",NAVY),(.18,"consensus",SLATE)):
                bars=ax.bar([i+offset for i in range(len(rows))],[r[key]/scale for r in rows],width=.35,label=key.title(),color=col)
                ax.bar_label(bars,fmt="%.2g",fontsize=8,padding=3)
            ax.set_xticks(range(len(rows)),[r["period_end"] for r in rows],rotation=25,ha="right")
            ax.set_ylabel(d["security"]["currency"]+" "+suffix)
            ax.set_title(basis+" | pre-release consensus",loc="left")
            ax.axhline(0,color="#D7E1E8");ax.legend();ax.margins(y=.2)
            fig.suptitle(label(d)+" | "+metric.upper()+" actual versus consensus")
            footer(fig,d,[s for r in rows for s in r["source_ids"]])
            return fig
        yield "earnings-"+metric+"-consensus.png",make
