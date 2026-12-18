"""Calendar of sourced upcoming dates; estimated dates are marked explicitly."""
from datetime import date,timedelta
from report_theme import TEAL,SLATE

def upcoming(d,days=90):
    cutoff=date.fromisoformat(d["as_of"])
    end=(cutoff+timedelta(days=days)).isoformat()
    rows=[r for r in d.get("events",[]) if r["state"] in ("scheduled","estimated") and r["event_date"] and
          d["as_of"]<=r["event_date"]<=end]
    return sorted(rows,key=lambda r:(r["event_date"],r["id"]))

def chart_specs(d,plt,footer,label):
    rows=upcoming(d)[:12]
    if not rows:return
    def make():
        fig,ax=plt.subplots(figsize=(10,max(3.2,len(rows)*.42)))
        dates=[date.fromisoformat(r["event_date"]) for r in rows]
        for i,r in enumerate(rows):
            estimated=r["state"]=="estimated"
            ax.scatter(dates[i],i,marker="D" if estimated else "o",color=SLATE if estimated else TEAL,s=36)
        ax.set_yticks(range(len(rows)),[r["title"][:60]+" ["+r["state"]+"]" for r in rows],fontsize=8)
        ax.invert_yaxis();ax.set_xlabel("Calendar date")
        fig.suptitle(label(d)+" | Next 90 days: supplied event dates")
        ax.set_title("Dates may change; up to 12 upcoming events shown",loc="left",fontsize=9)
        fig.autofmt_xdate()
        footer(fig,d,[s for r in rows for s in r["source_ids"]]);return fig
    yield "event-calendar.png",make
