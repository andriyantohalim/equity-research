"""Separate reported growth, organic bridge, dilution, margins and cash conversion."""
from advanced_common import inputs, output, ratio, diff, total, growth, adjacent

FIELDS={k:"signed" for k in ("eps","net_income","operating_income","cfo","gross_profit","organic_growth","fx_effect","ma_effect","other_effect")}
FIELDS.update({k:"nonnegative" for k in ("revenue","capex","diluted_shares")})


def calculate(d):
    x=inputs(d,"growth_quality",FIELDS,("FY",),("operating",))
    rows=[]
    prev=None
    for r in x["rows"] if x else []:
        g=r.get
        p=prev if prev and adjacent(prev,r) else {}
        rev_growth=growth(g("revenue"),p.get("revenue"))
        bridge=total(g("organic_growth"),g("fx_effect"),g("ma_effect"),g("other_effect"))
        residual=diff(rev_growth,bridge)
        if residual is not None and abs(residual)>.01:
            raise ValueError("growth bridge differs from reported growth by more than one percentage point")
        margin=ratio(g("operating_income"),g("revenue"))
        fcf=diff(g("cfo"),g("capex"))
        rows.append({"date":r["date"],"revenue_growth":rev_growth,"organic_growth":g("organic_growth"),"bridge_residual":residual,
                     "eps_growth":growth(g("eps"),p.get("eps")),"net_income_growth":growth(g("net_income"),p.get("net_income")),
                     "diluted_share_growth":growth(g("diluted_shares"),p.get("diluted_shares")),"operating_margin":margin,
                     "margin_change":diff(margin,ratio(p.get("operating_income"),p.get("revenue"))),"fcf_margin":ratio(fcf,g("revenue")),
                     "cash_conversion":ratio(g("cfo"),g("net_income")),"source_ids":sorted(set(r["source_ids"]+p.get("source_ids",[])))})
        prev=r
    return output(x,rows,"Organic, FX, M&A and other contributions require a comparable issuer-reconciled additive bridge; missing inputs are not inferred. Growth from nonpositive bases is unavailable; EPS growth is not proof of organic growth.")
