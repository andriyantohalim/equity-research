"""Additional static valuation charts, using only validated calculation results."""
import math
from report_theme import NAVY,TEAL,SLATE,RED,RULE
from report_charts import annotate_bars,currency_scale

def chart_specs(d,values,market,plt,footer,label):
    """Yield chart factories; no invented ranges, prices or comparison data."""
    currency=d["security"]["currency"]
    def finish(fig,title,ids):
        fig.suptitle(label(d)+" | "+title,color=NAVY)
        footer(fig,d,ids)
        return fig
    base=next((x for x in values if x["name"].strip().lower()=="base"),None)
    base_input=next((x for x in d.get("valuation",[]) if x["name"].strip().lower()=="base"),None)
    if base and base_input:
        def bridge():
            fig,ax=plt.subplots(figsize=(9,4.7))
            ev=base["enterprise_value"]
            items=[("DCF EV",min(0,ev),abs(ev),SLATE)]
            previous=ev
            for name,delta in (("Cash",base_input["cash"]),("Debt",-base_input["debt"]),("Other",base_input.get("other_equity_adjustments",0))):
                items.append((name,min(previous,previous+delta),abs(delta),TEAL if delta>=0 else RED))
                previous+=delta
            items.append(("Equity value",min(0,previous),abs(previous),NAVY))
            factor,suffix=currency_scale([i[1] for i in items]+[i[2] for i in items])
            ax.bar([i[0] for i in items],[i[2]/factor for i in items],bottom=[i[1]/factor for i in items],color=[i[3] for i in items])
            ax.axhline(0,color=RULE)
            ax.set_ylabel(currency+(" "+suffix if suffix else ""))
            return finish(fig,"Base DCF enterprise-to-equity bridge",base["source_ids"])
        yield "valuation-bridge.png",bridge
        cells=[x for x in base["sensitivity"] if x["per_share"] is not None and math.isfinite(x["per_share"])]
        if cells:
            def heatmap():
                ws=sorted({x["wacc"] for x in cells})
                gs=sorted({x["growth"] for x in cells})
                grid={(x["wacc"],x["growth"]):x["per_share"] for x in cells}
                z=[[grid.get((w,g),math.nan) for g in gs] for w in ws]
                fig,ax=plt.subplots(figsize=(8,5))
                im=ax.imshow(z,aspect="auto",cmap="viridis")
                ax.set_xticks(range(len(gs)),[f"{g:.1%}" for g in gs])
                ax.set_yticks(range(len(ws)),[f"{w:.1%}" for w in ws])
                ax.set_xlabel("Terminal growth")
                ax.set_ylabel("WACC")
                fig.colorbar(im,ax=ax,label=currency+"/share (estimate)")
                for i,w in enumerate(ws):
                    for j,g in enumerate(gs):
                        if (w,g) in grid:
                            ax.text(j,i,f"{grid[w,g]:.4g}",ha="center",va="center",color="white",fontsize=8,
                                    bbox={"facecolor":"#17354B","alpha":.8,"edgecolor":"none","pad":1})
                return finish(fig,"Base DCF sensitivity",base["source_ids"])
            yield "valuation-sensitivity.png",heatmap
    peers=[x for x in market.get("relative",[]) if x["fair_value_per_share"] is not None]
    if values or peers:
        def comparison():
            fig,ax=plt.subplots(figsize=(9,4.8))
            rows=[("DCF "+v["name"],v["per_share"],v["source_ids"]) for v in values]
            rows.extend((x["method"].upper()+" benchmark",x["fair_value_per_share"],x["source_ids"]) for x in peers)
            bars=ax.barh([x[0] for x in rows],[x[1] for x in rows],color=SLATE)
            annotate_bars(ax,bars)
            ax.invert_yaxis()
            m=market.get("market",{})
            ids=[s for x in rows for s in x[2]]
            if m.get("price") is not None:
                ax.axvline(m["price"],linestyle="--",color=TEAL,label="Verified reference price")
                ids.extend(m["source_ids"])
                ax.legend()
            ax.set_xlabel(currency+"/share (conditional estimates)")
            ax.grid(axis="x",alpha=.25)
            return finish(fig,"Valuation method comparison",ids)
        yield "valuation-methods.png",comparison

def conditional_ranges(values):
    out=[]
    for row in values:
        numbers=[c["per_share"] for c in row.get("sensitivity",[]) if c["per_share"] is not None and math.isfinite(c["per_share"])]
        if numbers:
            out.append((row["name"],min(numbers),max(numbers),row["source_ids"]))
    return out

def additional_specs(d,values,plt,footer,label):
    ranges=conditional_ranges(values)
    if ranges:
        def football():
            fig,ax=plt.subplots(figsize=(9,4))
            for i,(name,low,high,_) in enumerate(ranges):
                ax.barh(i,high-low,left=low,height=.42,color=TEAL)
                ax.plot([low,high],[i,i],"|",color=NAVY,markersize=10)
            ax.set_yticks(range(len(ranges)),[r[0] for r in ranges])
            ax.set_xlabel(d["security"]["currency"]+"/share")
            ax.set_title("Range of valid sensitivity-grid estimates; not a prediction",loc="left")
            fig.suptitle(label(d)+" | Conditional DCF sensitivity ranges")
            footer(fig,d,[s for r in ranges for s in r[3]])
            return fig
        yield "valuation-conditional-ranges.png",football
    base=next((v for v in values if v["name"].lower()=="base"),None)
    if base and base.get("forecast"):
        def forecast():
            fig,ax=plt.subplots(figsize=(9,4))
            rows=base["forecast"]
            scale,suffix=currency_scale([r["fcff"] for r in rows]+[r["pv_fcff"] for r in rows])
            for off,key,col in ((-.18,"fcff",TEAL),(.18,"pv_fcff",SLATE)):
                ax.bar([i+off for i in range(len(rows))],[r[key]/scale for r in rows],width=.35,label=key,color=col)
            ax.set_xticks(range(len(rows)),[str(r["year"]) for r in rows])
            ax.set_xlabel("Model forecast year");ax.set_ylabel(d["security"]["currency"]+" "+suffix)
            ax.axhline(0,color=RULE);ax.legend()
            fig.suptitle(label(d)+" | Conditional base forecast cash flows")
            footer(fig,d,base["source_ids"]);return fig
        yield "valuation-forecast-cash-flow.png",forecast
    from valuation_history import calculate
    history=calculate(d)
    rows=history["rows"]
    if not rows:return
    for key in ("pe","ev_ebitda","pb","p_fcf","p_affo","p_nav","p_tbv"):
        observed=[r["multiples"].get(key) for r in rows]
        if sum(v is not None for v in observed)<3:continue
        def trend(key=key,observed=observed):
            import datetime as dt
            from statistics import median
            fig,ax=plt.subplots(figsize=(9,4))
            dates=[dt.date.fromisoformat(r["date"]) for r in rows]
            ax.plot(dates,[v if v is not None else math.nan for v in observed],color=TEAL,marker=".",lw=1.5)
            ax.axhline(median(v for v in observed if v is not None),color=SLATE,linestyle="--",label="Displayed sample median")
            ax.set_ylabel("Multiple (x)");ax.legend();fig.autofmt_xdate()
            fig.suptitle(label(d)+" | Historical "+key.replace("_","/").upper())
            footer(fig,d,[s for r in rows for s in r["source_ids"]]);return fig
        yield "valuation-history-"+key.replace("_","-")+".png",trend
