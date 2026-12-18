"""Transparent cross-sectional factor percentiles; no composite or expected return."""
from advanced_common import inputs, output, finite, percentile, day

FIELDS={"ticker":"text","exchange":"text","earnings_yield":"signed","roic":"signed","revenue_growth":"signed","momentum_12_1":"signed","net_debt_ebitda":"signed","volatility":"nonnegative"}
DIRECTION={"earnings_yield":1,"roic":1,"revenue_growth":1,"momentum_12_1":1,"net_debt_ebitda":-1,"volatility":-1}


def calculate(d):
    x=inputs(d,"factor_analysis",FIELDS,("same_date_cohort",),("operating",),kind="cross_section",max_rows=250)
    rows=x["rows"] if x else []
    subject=[r for r in rows if (r.get("ticker"),r.get("exchange"))==(d["security"].get("ticker"),d["security"].get("exchange"))]
    if rows and len(subject)!=1:
        raise ValueError("subject listing missing from factor cohort")
    results=[]
    if subject:
        s=subject[0]
        recent=0<=(day(d["as_of"])-day(s["date"])).days<=4
        for key,direction in DIRECTION.items():
            v=s.get(key)
            peer=[r[key]*direction for r in rows if r is not s and finite(r.get(key))]
            results.append({"factor":key,"value":v,"peer_count":len(peer),"direction":"higher" if direction>0 else "lower","percentile":percentile(v*direction,peer) if recent and finite(v) and len(peer)>=5 else None})
    return output(x,results,"Sourced point-in-time, comparable operating-company cohort; minimum five valid peers per factor. Momentum uses total return excluding the latest month; volatility uses comparable return window. No aggregate ranking, backtest or expected return.")
