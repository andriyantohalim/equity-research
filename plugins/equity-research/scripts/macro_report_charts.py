"""Point-in-time macro observations; distinct units and geographies never mix."""
from collections import defaultdict
from datetime import date
from report_theme import TEAL,NAVY

def series(d):
    groups=defaultdict(lambda:defaultdict(list))
    for r in d.get("macro_observations",[]):
        if r["kind"]=="actual":
            groups[(r["indicator"],r["geography"],r["unit"])][r["period_end"]].append(r)
    out={}
    for key,periods in groups.items():
        rows=[]
        for day,candidates in sorted(periods.items()):
            latest=max(r["available_on"] for r in candidates)
            same=[r for r in candidates if r["available_on"]==latest]
            if len({r["value"] for r in same})!=1:continue
            rows.append(dict(same[0],source_ids=sorted({s for r in same for s in r["source_ids"]})))
        if len(rows)>=2:out[key]=rows
    return out

def chart_specs(d,plt,footer,label):
    for index,(key,rows) in enumerate(sorted(series(d).items())[:6],1):
        indicator,geography,unit=key
        def make(rows=rows,indicator=indicator,geography=geography,unit=unit):
            fig,ax=plt.subplots(figsize=(9,4))
            ax.plot([date.fromisoformat(r["period_end"]) for r in rows],[r["value"] for r in rows],color=TEAL,marker=".")
            ax.set_ylabel(unit.replace("_"," "))
            ax.set_title(geography+" | latest supplied vintages at research cutoff",loc="left")
            fig.suptitle(indicator+" | Historical economic observations",color=NAVY)
            fig.autofmt_xdate()
            footer(fig,d,[s for r in rows for s in r["source_ids"]]);return fig
        yield "macro-series-"+str(index)+".png",make
