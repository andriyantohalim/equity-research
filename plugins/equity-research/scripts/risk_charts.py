"""Historical observed close-to-close return distributions, not forecasts."""
import math
from report_theme import TEAL,NAVY,SLATE

def returns(prices):
    return [b["close"]/a["close"]-1 for a,b in zip(prices,prices[1:])]

def chart_specs(d,plt,footer,label):
    p=d.get("prices",[])[-253:]
    values=returns(p)
    if len(values)<20:return
    def make():
        from statistics import median
        fig,ax=plt.subplots(figsize=(9,4))
        sample=[100*v for v in values]
        ax.hist(sample,bins=min(30,max(5,int(math.sqrt(len(sample))))),color=TEAL,edgecolor="white")
        ax.axvline(100*median(values),linestyle="--",color=NAVY,label="Sample median")
        ax.axvline(0,color=SLATE,lw=.8)
        ax.set_xlabel("Observed close-to-close change (%)");ax.set_ylabel("Session count")
        ax.set_title(p[0]["date"]+" to "+p[-1]["date"]+" | n="+str(len(values))+" | "+d["price_basis"],loc="left")
        ax.legend();fig.suptitle(label(d)+" | Historical price-change distribution")
        footer(fig,d,[r["source_id"] for r in p]);return fig
    yield "price-return-distribution.png",make
