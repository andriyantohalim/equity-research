"""Historical applicable accounting screens; never mix model variants."""
from report_theme import TEAL,SLATE

def history(d):
    from financial_health import calculate
    x=d.get("financial_health",{})
    rows=x.get("annual",[])
    out=[]
    for i,r in enumerate(rows):
        snapshot=dict(d,financial_health=dict(x,annual=rows[:i+1]))
        result=calculate(snapshot)
        out.append((r["period_end"],result))
    return out

def chart_specs(d,plt,footer,label):
    rows=history(d)
    for key in ("altman","beneish","piotroski"):
        observed=[(date,r[key]) for date,r in rows if r[key].get("score") is not None]
        if not observed:continue
        variants={r["model"] for _,r in observed}
        if len(variants)!=1:continue
        def make(key=key,observed=observed):
            import math
            fig,ax=plt.subplots(figsize=(9,4))
            dates=[date for date,_ in rows]
            values={date:r["score"] for date,r in observed}
            ax.plot(dates,[values.get(date,math.nan) for date in dates],marker="o",color=TEAL)
            r=observed[-1][1]
            if key=="altman":
                for cutoff in r["cutoffs"]:ax.axhline(cutoff,color=SLATE,linestyle="--",lw=.8,label=f"Model cutoff {cutoff:g}")
                ax.legend()
            elif key=="beneish":
                ax.axhline(r["cutoff"],color=SLATE,linestyle="--",label="Model cutoff");ax.legend()
            elif key=="piotroski":
                ax.set_ylim(-.3,9.3)
            ax.set_ylabel("Model score");ax.tick_params(axis="x",rotation=30)
            ax.set_title(r["model"],loc="left",fontsize=10)
            fig.suptitle(label(d)+" | Historical accounting diagnostic")
            footer(fig,d,[s for _,r in observed for s in r["source_ids"]])
            return fig
        yield "health-"+key+"-history.png",make
