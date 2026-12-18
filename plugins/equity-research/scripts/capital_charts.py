"""Cash deployment exhibits using existing validated capital allocation analytics."""
from report_theme import NAVY,TEAL,SLATE
from report_charts import currency_scale

def chart_data(d):
    from capital_allocation import calculate
    rows=calculate(d)["rows"][-8:]
    return rows

def chart_specs(d,plt,footer,label):
    rows=chart_data(d)
    if not rows:return
    metrics=(("fcf","Free cash flow",TEAL),("gross_cash_returns","Gross cash returns",NAVY),
             ("net_buybacks","Net repurchases",SLATE))
    available=[(k,n,c) for k,n,c in metrics if any(r[k] is not None for r in rows)]
    if not available:return
    def make():
        fig,ax=plt.subplots(figsize=(9,4.5))
        scale,suffix=currency_scale([r[k] for r in rows for k,_,_ in available])
        width=.75/len(available)
        for j,(key,name,color) in enumerate(available):
            points=[(i,r[key]) for i,r in enumerate(rows) if r[key] is not None]
            ax.bar([i+(j-(len(available)-1)/2)*width for i,_ in points],[v/scale for _,v in points],
                   width=width*.95,label=name,color=color)
        ax.set_xticks(range(len(rows)),[r["date"] for r in rows],rotation=25,ha="right")
        ax.set_ylabel(d["security"]["currency"]+" "+suffix)
        ax.axhline(0,color="#D7E1E8");ax.legend()
        fig.suptitle(label(d)+" | Historical cash deployment")
        ax.set_title("Selected cash flows; not additive or a full reconciliation",loc="left",fontsize=9)
        footer(fig,d,[s for r in rows for s in r["source_ids"]]);return fig
    yield "capital-cash-deployment.png",make
