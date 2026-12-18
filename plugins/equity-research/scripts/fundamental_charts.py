"""Small multiples for observed standalone fiscal periods; no interpolation."""
from report_charts import currency_scale
from report_theme import NAVY,TEAL,SLATE,RED

METRICS=(("revenue","Revenue",NAVY),("operating_income","Operating income",TEAL),
         ("net_income","Net income",SLATE),("fcf","Free cash flow",TEAL))

def series(rows):
    data=[]
    for key,title,color in METRICS:
        values=[]
        for row in rows:
            value=row.get(key)
            if key=="fcf":
                c,x=row.get("cfo"),row.get("capex")
                value=c-x if c is not None and x is not None else None
            values.append(value)
        if any(v is not None for v in values):
            data.append((key,title,color,values))
    return data

def chart_specs(d,plt,footer,label):
    for period,limit in (("annual",5),("quarter",8)):
        rows=[r for r in d["financials"] if r["period_type"]==period][-limit:]
        values=series(rows)
        if len(rows)<2 or not values:
            continue
        def make(rows=rows,values=values,period=period):
            fig,axes=plt.subplots(2,2,figsize=(10,5.8))
            dates=[r["period_end"] for r in rows]
            for ax,(key,title,color,nums) in zip(axes.flat,values):
                scale,suffix=currency_scale(nums)
                present=[i for i,v in enumerate(nums) if v is not None]
                heights=[nums[i]/scale for i in present]
                bars=ax.bar(present,heights,color=[color if v>=0 else RED for v in heights],width=.65)
                ax.set_xticks(range(len(dates)),dates,rotation=40,ha="right",fontsize=7)
                ax.axhline(0,color="#D7E1E8",lw=.8)
                ax.set_title(title,loc="left")
                ax.set_ylabel(d["security"]["currency"]+" "+suffix)
                ax.bar_label(bars,fmt="%.2g",fontsize=7,padding=2)
                ax.margins(y=.18)
            for ax in list(axes.flat)[len(values):]:
                ax.set_visible(False)
            fig.suptitle(label(d)+" | "+("Annual" if period=="annual" else "Standalone quarterly")+" financials")
            footer(fig,d,[r["source_id"] for r in rows])
            return fig
        yield "financial-"+("annual" if period=="annual" else "quarterly")+"-dashboard.png",make
