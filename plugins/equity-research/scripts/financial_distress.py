"""Altman variants and Ohlson 1980 model 1 (exploratory, not calibrated)."""
import math
from financial_analytics import annual_rows, consecutive, delta, finite, model, ratio, sources, run_cli

COEFFICIENTS={
 "public_manufacturing":(1.2,1.4,3.3,.6,1.0),
 "private_manufacturing":(.717,.847,3.107,.420,.998),
 "nonmanufacturing":(6.56,3.26,6.72,1.05),
}
THRESHOLDS={"public_manufacturing":(1.81,2.99),"private_manufacturing":(1.23,2.9),"nonmanufacturing":(1.1,2.6)}

def altman(row,profile):
    if profile not in COEFFICIENTS:
        return {"model":"altman","status":"not_applicable","value":None,"classification":None,"source_ids":sources(row)}
    a=row.get("assets")
    c={"working_capital_assets":ratio(delta(row.get("current_assets"),row.get("current_liabilities")),a),
       "retained_earnings_assets":ratio(row.get("retained_earnings"),a),
       "ebit_assets":ratio(row.get("operating_income"),a),
       "equity_liabilities":ratio(row.get("market_cap_at_period_end" if profile=="public_manufacturing" else "equity"),row.get("liabilities"))}
    if profile!="nonmanufacturing":
        c["sales_assets"]=ratio(row.get("revenue"),a)
    low,high=THRESHOLDS[profile]
    return model("altman_"+profile,c,dict(zip(c,COEFFICIENTS[profile])),lambda z:"distress" if z<low else "safe_zone" if z>high else "grey_zone",sources(row))

def ohlson(row,previous,profile):
    if profile!="public_manufacturing":
        return {"model":"ohlson_1980_m1","status":"not_applicable","value":None,"classification":None,"source_ids":sources(row)}
    a,l,ni,pni=(row.get("assets"),row.get("liabilities"),row.get("net_income"),previous.get("net_income"))
    deflator=row.get("gnp_price_index_1968")
    # Absolute USD assets and GNP price-level index normalized to 1968=100.
    size=ratio(a,deflator) if row.get("currency")=="USD" else None
    c={"intercept":1,"size":math.log(size) if size and size>0 else None,"liabilities_assets":ratio(l,a),
       "working_capital_assets":ratio(delta(row.get("current_assets"),row.get("current_liabilities")),a),
       "current_liabilities_assets":ratio(row.get("current_liabilities"),row.get("current_assets")),
       "negative_equity":int(l>a) if finite(l) and finite(a) else None,"income_assets":ratio(ni,a),
       "funds_liabilities":ratio(row.get("funds_from_operations_ohlson"),l),
       "two_losses":int(ni<0 and pni<0) if finite(ni) and finite(pni) else None,
       "income_change":ratio(delta(ni,pni),abs(ni)+abs(pni)) if finite(ni) and finite(pni) else None}
    out=model("ohlson_1980_m1",c,dict(zip(c,(-1.32,-.407,6.03,-1.43,.0757,-1.72,-2.37,-1.83,.285,-.521))),lambda _: "uncalibrated",sources(row,previous))
    z=out["value"]
    out["model_implied_probability"]=None if z is None else (1/(1+math.exp(-z)) if z>=0 else math.exp(z)/(1+math.exp(z)))
    return out

def calculate(snapshot):
    from academic_models import zmijewski
    rows=annual_rows(snapshot)
    profile=snapshot["security"].get("analytics_profile","unknown")
    result=[]
    for i,r in enumerate(rows):
        p=rows[i-1] if i and consecutive(r,rows[i-1]) else {}
        result.append({"period_end":r["period_end"],"altman":altman(r,profile),"ohlson":ohlson(r,p,profile),
                       "zmijewski":zmijewski(r) if profile in COEFFICIENTS else {"value":None,"status":"not_applicable"},
                       "interest_coverage":ratio(r.get("operating_income"),r.get("interest_expense")) if profile in COEFFICIENTS else None,
                       "net_debt_ebitda":ratio(delta(r.get("debt"),r.get("cash")),r.get("ebitda")) if profile in COEFFICIENTS else None,
                       "current_ratio":ratio(r.get("current_assets"),r.get("current_liabilities")),"source_ids":sources(r,p)})
    return {"as_of":snapshot["as_of"],"profile":profile,"periods":result,
            "limitations":["Historical screening thresholds, not guarantees. Ohlson probability is uncalibrated; original US manufacturing sample and definitions required. Review debt maturities, covenants and liquidity separately."]}

if __name__=="__main__":
    raise SystemExit(run_cli(calculate))
