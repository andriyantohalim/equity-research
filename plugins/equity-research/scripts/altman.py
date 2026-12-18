"""Altman original listed manufacturing Z and non-manufacturing Z-double-prime."""
from financial_health import context, ratio, subtract, result


def calculate(d):
    x=context(d)
    sector=x.get("sector")
    rows=x.get("annual",[])
    ids=x.get("source_ids",[])
    if sector not in ("public_manufacturing","nonmanufacturing_operating") or not rows:
        return result("Altman",{},ids,reason="No applicable sourced annual data; financials, REITs and unclassified issuers excluded.")
    r=rows[-1]
    manufacturing=sector=="public_manufacturing"
    a,l=r.get("assets"),r.get("liabilities")
    c={"X1":ratio(subtract(r.get("current_assets"),r.get("current_liabilities")),a),
       "X2":ratio(r.get("retained_earnings"),a),
       "X3":ratio(r.get("ebit"),a),
       "X4":ratio(r.get("market_equity") if manufacturing else r.get("equity"),l)}
    if manufacturing:
        c["X5"]=ratio(r.get("revenue"),a)
    weights=(1.2,1.4,3.3,.6,1.0) if manufacturing else (6.56,3.26,6.72,1.05)
    low,high=(1.81,2.99) if manufacturing else (1.1,2.6)
    score=sum(v*w for v,w in zip(c.values(),weights)) if all(v is not None for v in c.values()) else None
    zone=None if score is None else "distress" if score<low else "lower_distress_screen" if score>high else "gray"
    return result("Altman Z (listed manufacturing)" if manufacturing else "Altman Z-double-prime (non-manufacturing, no constant)",
                  c,ids+r["source_ids"],score,period_end=r["period_end"],zone=zone,cutoffs=[low,high],
                  limitation="Historical screening zones, not a bankruptcy probability or guarantee; use sector and filing context.")
