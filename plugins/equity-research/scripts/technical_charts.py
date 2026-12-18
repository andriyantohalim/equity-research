"""Session-indexed candlesticks; analytics are calculated before display slicing."""
import math

def window(prices, indicators, sessions=126):
    if not isinstance(sessions,int) or isinstance(sessions,bool) or sessions<1:
        raise ValueError("Invalid display session count")
    if len(prices)!=len(indicators) or any(p["date"]!=t["date"] for p,t in zip(prices,indicators)):
        raise ValueError("Price and indicator dates must align")
    return prices[-sessions:], indicators[-sessions:]

def make_recent(d, indicators, footer, label, sessions=126, granularity='daily'):
    import mplfinance as mpf
    import pandas as pd
    from report_theme import TEAL, RED, NAVY, MUTED
    p,t=window(d["prices"],indicators,sessions)
    if not p:
        raise ValueError("No OHLCV observations")
    frame=pd.DataFrame([{k.title():r[k] for k in ("open","high","low","close","volume")} for r in p],
                       index=pd.to_datetime([r["date"] for r in p]))
    colors=mpf.make_marketcolors(up=TEAL,down=RED,edge="inherit",wick="inherit",volume="inherit")
    style=mpf.make_mpf_style(marketcolors=colors,base_mpf_style="default",
                             gridcolor="#D7E1E8",gridstyle=":",facecolor="white")
    additions=[]
    for key,col in (("sma20","#C58C30"),("sma50",NAVY),("sma200","#8B79AE")):
        values=[r[key] if r[key] is not None else math.nan for r in t]
        if any(math.isfinite(v) for v in values):
            additions.append(mpf.make_addplot(pd.Series(values,index=frame.index),
                             color=col,width=1.0,label=key.upper()))
    kw={"type":"candle","volume":True,"style":style,"returnfig":True,
        "figsize":(10,5.4),"datetime_format":"%b %d","xrotation":0,
        "ylabel":d["security"]["currency"]+"/share","ylabel_lower":"Volume (shares)",
        "show_nontrading":False,"warn_too_much_data":1000}
    if additions:
        kw["addplot"]=additions
    fig,axes=mpf.plot(frame,**kw)
    axes[0].set_title(f'{p[0]["date"]} to {p[-1]["date"]} | {len(p)} observed {granularity} bars')
    axes[0].axhline(p[-1]["close"],color=MUTED,linestyle=":",linewidth=.8)
    if additions:
        axes[0].legend(loc="best",fontsize=8)
    fig.suptitle(label(d)+" | "+d["price_basis"]+" OHLCV",color=NAVY)
    # Indicators can use earlier observations, so retain their upstream sources.
    footer(fig,d,[r["source_id"] for r in d["prices"]])
    return fig

def weekly_ohlcv(prices):
    """Aggregate supplied sessions by ISO week; never claim complete trading weeks."""
    from datetime import date
    groups={}
    for r in prices:
        y,w,_=date.fromisoformat(r["date"]).isocalendar()
        groups.setdefault((y,w),[]).append(r)
    out=[]
    for rows in groups.values():
        out.append({"date":rows[-1]["date"],"open":rows[0]["open"],
                    "high":max(r["high"] for r in rows),"low":min(r["low"] for r in rows),
                    "close":rows[-1]["close"],"volume":sum(r["volume"] for r in rows),
                    "source_id":rows[-1]["source_id"],"source_ids":sorted({r["source_id"] for r in rows})})
    return out

def make_weekly(d,footer,label):
    rows=weekly_ohlcv(d["prices"])[-104:]
    snapshot=dict(d,prices=rows)
    indicators=[{"date":r["date"],"sma20":None,"sma50":None,"sma200":None} for r in rows]
    def weekly_footer(fig,_,ids):
        footer(fig,d,[s for r in rows for s in r["source_ids"]])
    return make_recent(snapshot,indicators,weekly_footer,label,sessions=104,
                       granularity="weekly (supplied sessions only)")
