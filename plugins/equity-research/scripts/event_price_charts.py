"""Observed event dates over historical prices, without causal attribution."""
from datetime import date
from report_theme import TEAL,NAVY,SLATE

def select(d):
    prices=d.get("prices",[])[-126:]
    if len(prices)<2:return prices,[]
    events=[r for r in d.get("events",[]) if r["state"]=="occurred" and r["event_date"] and
            prices[0]["date"]<=r["event_date"]<=prices[-1]["date"]]
    return prices,sorted(events,key=lambda r:(r["event_date"],r["id"]))[-6:]

def chart_specs(d,plt,footer,label):
    prices,events=select(d)
    if not events:return
    def make():
        fig,ax=plt.subplots(figsize=(10,5))
        days=[date.fromisoformat(r["date"]) for r in prices]
        ax.plot(days,[r["close"] for r in prices],color=TEAL,lw=1.6)
        grouped={}
        for i,r in enumerate(events,1):
            grouped.setdefault(r["event_date"],[]).append(str(i))
        for day,numbers in grouped.items():
            when=date.fromisoformat(day)
            ax.axvline(when,linestyle=":",color=SLATE,lw=.8)
            ax.text(when,.98,",".join(numbers),transform=ax.get_xaxis_transform(),ha="center",va="top",color=NAVY,fontsize=8)
        ax.set_ylabel(d["security"]["currency"]+"/share")
        ax.set_title(d["price_basis"]+" | calendar dates, not measured reactions",loc="left")
        fig.suptitle(label(d)+" | Historical price and reported events")
        ax.margins(y=.15);fig.autofmt_xdate()
        lines=[str(i)+". "+r["event_date"]+" "+r["title"][:64] for i,r in enumerate(events,1)]
        fig.text(.05,.065,"\n".join(lines[:3]),fontsize=7,va="bottom")
        fig.text(.53,.065,"\n".join(lines[3:]),fontsize=7,va="bottom")
        footer(fig,d,[r["source_id"] for r in prices]+[s for r in events for s in r["source_ids"]])
        fig.tight_layout(rect=(0,.23,1,.94))
        return fig
    yield "event-price-history.png",make
