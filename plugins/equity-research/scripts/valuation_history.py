"""Historical comparable valuation multiples, not a timing signal."""
from advanced_common import inputs, output, ratio, percentile, quantiles, day

FIELDS={k:"signed" for k in ("enterprise_value","earnings","ebitda","book_equity","fcf","affo","nav_equity","tangible_book")}
FIELDS.update({"market_cap":"nonnegative","revenue":"nonnegative"})


def calculate(d):
    x=inputs(d,"valuation_history",FIELDS,("FY","TTM"),("operating", "bank", "reit"),kind="point",max_rows=1200)
    rows=[]
    for r in x["rows"] if x else []:
        g=r.get
        m={"pe":ratio(g("market_cap"),g("earnings")),"pb":ratio(g("market_cap"),g("book_equity")),"p_fcf":ratio(g("market_cap"),g("fcf")),"ev_ebitda":ratio(g("enterprise_value"),g("ebitda")),"ev_sales":ratio(g("enterprise_value"),g("revenue"))}
        if x["sector"]=="bank":
            m={"pe":m["pe"],"pb":m["pb"],"p_tbv":ratio(g("market_cap"),g("tangible_book"))}
        elif x["sector"]=="reit":
            m={"p_affo":ratio(g("market_cap"),g("affo")),"p_nav":ratio(g("market_cap"),g("nav_equity"))}
        rows.append({"date":r["date"],"multiples":{k:v if v is not None and v>0 else None for k,v in m.items()},"source_ids":r["source_ids"]})
    summaries={}
    if rows:
        last=rows[-1]
        recent=0<=(day(d["as_of"])-day(last["date"])).days<=4
        for key,v in last["multiples"].items():
            past=[r["multiples"][key] for r in rows[:-1] if r["multiples"][key] is not None]
            summaries[key]={"latest":v,"prior_count":len(past),"prior_quantiles":quantiles(past) if len(past)>=5 else {},"percentile":percentile(v,past) if recent and len(past)>=5 else None}
    return output(x,rows,"Use regular-session raw market values and filing data available on each observation date. Same basis and sampling cadence; no interpolation. Latest percentile requires a recent observation and at least five prior valid observations; historical rank is not intrinsic value.",summary=summaries)
