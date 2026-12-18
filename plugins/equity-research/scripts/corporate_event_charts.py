"""Canonical corporate event exhibits; no new data or financial assumptions."""
from corporate_events import calculate, timestamp
from report_charts import currency_scale
from report_theme import NAVY, TEAL, SLATE


def chart_specs(d, plt, footer, label):
    if "corporate_events" not in d:
        return
    result=calculate(d["corporate_events"])
    events=[e for e in result["latest_events"] if e["materiality"]!="low" and e["status"] not in ("rumor","disputed")]
    if events:
        def timeline():
            fig,ax=plt.subplots(figsize=(10,max(2.8,.48*len(events)+1.5)))
            dates=[timestamp(e["available_at"]).date() for e in events]
            ax.scatter(dates,range(len(events)),color=TEAL,s=55)
            ax.set_yticks(range(len(events)),[e["title"][:60]+" | "+e["status"] for e in events])
            ax.set_xlabel("Verified disclosure date")
            ax.grid(axis="x",alpha=.2)
            fig.autofmt_xdate()
            fig.suptitle(label(d)+" | Corporate developments")
            footer(fig,d,[s for e in events for s in e["source_ids"]])
            return fig
        yield "corporate-timeline.png",timeline
    study=result["market_study"]
    if study:
        rows=[(e["id"],n,w) for e in study["events"] for n,w in e["windows"].items() if w["status"]=="descriptive"]
        if rows:
            def reactions():
                fig,ax=plt.subplots(figsize=(10,max(3,.38*len(rows)+1.6)))
                ax.barh(range(len(rows)),[100*w["excess_return"] for _,_,w in rows],color=SLATE)
                ax.set_yticks(range(len(rows)),[i+" | "+n+" sessions" for i,n,_ in rows])
                ax.axvline(0,color=NAVY,lw=.8)
                ax.set_xlabel("Benchmark-subtracted return (percentage points)")
                fig.suptitle(label(d)+" | Event-window returns vs "+study["benchmark"])
                footer(fig,d,[s for _,_,w in rows for s in w["source_ids"]])
                return fig
            yield "corporate-event-returns.png",reactions
    impacts={i["event_id"]:i for i in result["impacts"]}
    rows=[]
    for e in events:
        m=impacts[e["id"]]["metrics"]
        v=m.get("net_annual_workforce_savings") or m.get("net_annual_disclosed_savings")
        if v is not None:
            rows.append((e,v))
    if rows:
        def savings():
            fig,ax=plt.subplots(figsize=(9,max(3,.6*len(rows)+1.6)))
            scale,unit=currency_scale([m["value"] for _,m in rows])
            ax.barh(range(len(rows)),[m["value"]/scale for _,m in rows],color=TEAL)
            ax.set_yticks(range(len(rows)),[e["title"][:55] for e,_ in rows])
            ax.axvline(0,color=NAVY,lw=.8)
            ax.set_xlabel(result["currency"]+" "+unit+" / year")
            fig.suptitle(label(d)+" | Conditional annual restructuring savings")
            footer(fig,d,[s for _,m in rows for s in m["source_ids"]])
            return fig
        yield "corporate-restructuring-savings.png",savings

    for i,e in enumerate(events):
        if e["kind"] not in ("acquisition","merger"):
            continue
        m=impacts[e["id"]]["metrics"].get("pro_forma_ebitda")
        if m is None:
            continue
        def bridge(event=e, metric=m):
            obs=event["observations"]
            vals=[obs[k]["value"] for k in ("buyer_ebitda","target_ebitda","annual_synergies","recurring_integration_costs")]
            vals[-1]=-vals[-1]
            scale,unit=currency_scale(vals+[metric["value"]])
            vals=[v/scale for v in vals]
            levels=[0]
            for v in vals:
                levels.append(levels[-1]+v)
            fig,ax=plt.subplots(figsize=(9,4))
            for x,v in enumerate(vals):
                ax.bar(x,abs(v),bottom=min(levels[x],levels[x+1]),color=TEAL if v>=0 else SLATE)
            ax.bar(4,levels[-1],color=NAVY)
            ax.set_xticks(range(5),["Buyer","Target","Synergies","Recurring costs","Pro forma"])
            ax.set_ylabel(result["currency"]+" "+unit+" / year")
            ax.axhline(0,color=NAVY,lw=.6)
            fig.suptitle(label(d)+" | Conditional acquisition EBITDA bridge")
            footer(fig,d,metric["source_ids"])
            return fig
        yield "corporate-acquisition-bridge-"+str(i+1)+".png",bridge
