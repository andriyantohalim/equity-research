"""Nine Piotroski accounting signals; missing components never count as failures."""
from financial_health import context, ratio, add, num, adjacent, result


def compare(a,b,op):
    return int(op(a,b)) if num(a) and num(b) else None


def calculate(d):
    x=context(d)
    rows=x.get("annual",[])
    ids=x.get("source_ids",[])
    if x.get("sector") not in ("public_manufacturing","nonmanufacturing_operating") or not rows:
        return result("Piotroski F-score",{},ids,reason="No applicable sourced annual data; financials and REITs excluded.")
    t=rows[-1]
    p=rows[-2] if len(rows)>=2 and adjacent(rows[-2],t) else {}
    pp=rows[-3] if p and len(rows)>=3 and adjacent(rows[-3],p) else {}
    def gt(a,b): return compare(a,b,lambda a,b:a>b)
    def lt(a,b): return compare(a,b,lambda a,b:a<b)
    def roa(r,prior): return ratio(r.get("income_continuing"),prior.get("assets"))
    def lev(r,prior):
        assets=add(r.get("assets"),prior.get("assets"))
        return ratio(r.get("long_term_debt"),assets/2 if assets is not None else None)
    def liquidity(r): return ratio(r.get("current_assets"),r.get("current_liabilities"))
    def margin(r): return ratio(r.get("gross_profit"),r.get("revenue"))
    def turnover(r,prior): return ratio(r.get("revenue"),prior.get("assets"))
    c={"positive_roa":gt(roa(t,p),0),
       "positive_cfo":gt(t.get("cfo"),0),
       "improving_roa":gt(roa(t,p),roa(p,pp)),
       "cash_exceeds_earnings":gt(ratio(t.get("cfo"),p.get("assets")),roa(t,p)),
       "lower_leverage":lt(lev(t,p),lev(p,pp)),
       "improving_liquidity":gt(liquidity(t),liquidity(p)),
       "no_equity_offering":int(not t["equity_offering"]) if type(t.get("equity_offering")) is bool else None,
       "improving_gross_margin":gt(margin(t),margin(p)),
       "improving_turnover":gt(turnover(t,p),turnover(p,pp))}
    passed=sum(v for v in c.values() if v is not None)
    observed=sum(v is not None for v in c.values())
    score=passed if observed==9 else None
    return result("Piotroski F-score (beginning-asset ROA, average-asset leverage)",c,
                  ids+t["source_ids"]+p.get("source_ids",[])+pp.get("source_ids",[]),score,
                  period_end=t["period_end"],observed=observed,possible_range=[passed,passed+9-observed],
                  limitation="Original high book-to-market research context; binary signals, not a return prediction or rating.")
