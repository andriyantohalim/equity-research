"""Eight-variable Beneish screen with explicitly labeled cash-flow accrual proxy."""
from financial_health import context, ratio, add, subtract, adjacent, result


def calculate(d):
    x=context(d)
    rows=x.get("annual",[])
    ids=x.get("source_ids",[])
    if x.get("sector") not in ("public_manufacturing","nonmanufacturing_operating") or len(rows)<2 or not adjacent(rows[-2],rows[-1]):
        return result("Beneish M-score",{},ids,reason="Two adjacent applicable annual periods required; financials and REITs excluded.")
    p,t=rows[-2:]
    def receivables(r): return ratio(r.get("receivables"),r.get("revenue"))
    def margin(r): return ratio(r.get("gross_profit"),r.get("revenue"))
    def quality(r):
        v=ratio(add(r.get("current_assets"),r.get("net_ppe")),r.get("assets"))
        return 1-v if v is not None and 0<=v<=1 else None
    def depreciation(r): return ratio(r.get("depreciation"),add(r.get("depreciation"),r.get("net_ppe")))
    def sga(r): return ratio(r.get("sga"),r.get("revenue"))
    def lev(r): return ratio(add(r.get("current_liabilities"),r.get("long_term_debt")),r.get("assets"))
    def index(a,b):
        return ratio(a,b) if a is not None and a>=0 else None
    mt,mp=margin(t),margin(p)
    c={"DSRI":index(receivables(t),receivables(p)),
       "GMI":index(mp,mt) if mp is not None and mp>0 else None,
       "AQI":index(quality(t),quality(p)),
       "SGI":index(t.get("revenue"),p.get("revenue")),
       "DEPI":index(depreciation(p),depreciation(t)),
       "SGAI":index(sga(t),sga(p)),
       "LVGI":index(lev(t),lev(p)),
       "TATA":ratio(subtract(t.get("income_continuing"),t.get("cfo")),t.get("assets"))}
    weights=(.920,.528,.404,.892,.115,-.172,-.327,4.679)
    score=-4.84+sum(v*w for v,w in zip(c.values(),weights)) if all(v is not None for v in c.values()) else None
    screen=None if score is None else "elevated_screen" if score>-1.78 else "below_or_at_cutoff"
    return result("Beneish eight-variable (cash-flow accrual proxy)",c,ids+p["source_ids"]+t["source_ids"],score,
                  period_end=t["period_end"],prior_period_end=p["period_end"],screen=screen,cutoff=-1.78,
                  sensitivity_cutoff=-2.22,above_sensitivity_cutoff=None if score is None else score>-2.22,
                  limitation="Historical screening coefficients and cutoff; cash-flow TATA proxy. A flag is not evidence of fraud, intent, or a calibrated probability.")
