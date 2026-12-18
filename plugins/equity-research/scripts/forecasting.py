"""Deterministic operating forecasts and cost of capital; supplemental, not a rating."""
import math

def real(x):
    if type(x) not in (int,float) or not math.isfinite(x):
        raise ValueError("Finite numeric input required")
    return x

def rate(x,lo=0,hi=1):
    x=real(x)
    if not lo<=x<=hi:
        raise ValueError("Rate outside supported interval")
    return x

def wacc(market_equity,market_debt,risk_free,beta,equity_risk_premium,pre_tax_debt_cost,tax_rate):
    e,d=real(market_equity),real(market_debt)
    if e<=0 or d<0:
        raise ValueError("Positive equity and nonnegative market debt required")
    rf=rate(risk_free,-.1,1)
    b=real(beta)
    if not 0<=b<=10:
        raise ValueError("Unsupported beta")
    erp=rate(equity_risk_premium)
    kd=rate(pre_tax_debt_cost)
    tax=rate(tax_rate)
    ke=rf+b*erp
    if ke<=0:
        raise ValueError("Cost of equity must be positive")
    ew,dw=e/(e+d),d/(e+d)
    result=ew*ke+dw*kd*(1-tax)
    if not math.isfinite(result) or not 0<result<1:
        raise ValueError("Invalid WACC")
    return {"cost_of_equity":ke,"after_tax_debt_cost":kd*(1-tax),"equity_weight":ew,"debt_weight":dw,"wacc":result}

def fcff_forecast(revenue,noncash_working_capital,years):
    revenue=real(revenue)
    wc=real(noncash_working_capital)
    if revenue<=0 or not isinstance(years,list) or not 1<=len(years)<=10:
        raise ValueError("Positive starting revenue and 1–10 explicit forecast years required")
    rows=[]
    for i,y in enumerate(years,1):
        revenue*=1+rate(y["revenue_growth"],-.99,3)
        ebit=revenue*rate(y["ebit_margin"],-2,1)
        tax=rate(y["tax_rate"])
        # No implicit tax credits from loss periods.
        nopat=ebit-max(ebit,0)*tax
        da=revenue*rate(y["da_pct_revenue"])
        capex=revenue*rate(y["capex_pct_revenue"],0,3)
        new_wc=revenue*rate(y["noncash_wc_pct_revenue"],-2,2)
        change=new_wc-wc
        row={"year":i,"revenue":revenue,"ebit":ebit,"nopat":nopat,"da":da,"capex":capex,
             "noncash_working_capital":new_wc,"delta_noncash_working_capital":change,
             "fcff":nopat+da-capex-change}
        for v in row.values(): real(v)
        rows.append(row)
        wc=new_wc
    return rows

def calculate(snapshot,assumptions):
    """Source-linked exploratory assumption package. Caller must verify sources independently."""
    from research import validate
    if validate(snapshot)["errors"]:
        raise ValueError("Invalid research snapshot")
    if assumptions.get("as_of")!=snapshot["as_of"] or assumptions.get("currency")!=snapshot["security"]["currency"]:
        raise ValueError("Assumption date/currency mismatch")
    known={x["id"] for x in snapshot["sources"]}
    for key in ("cost_of_capital","forecast"):
        record=assumptions[key]
        refs=record.get("source_ids")
        if not isinstance(refs,list) or not refs or not all(isinstance(x,str) and x in known for x in refs) or not isinstance(record.get("rationale"),str) or not record["rationale"].strip():
            raise ValueError("Missing sourced assumption rationale: "+key)
    cost=assumptions["cost_of_capital"]
    forecast=assumptions["forecast"]
    c=wacc(**cost["inputs"])
    flows=fcff_forecast(**forecast["inputs"])
    return {"status":"exploratory","rating":"NO_RATING","as_of":snapshot["as_of"],"currency":assumptions["currency"],
            "cost_of_capital":c,"forecast":flows,"fcff":[x["fcff"] for x in flows],
            "source_ids":sorted(set(cost["source_ids"]+forecast["source_ids"])),
            "assumptions":assumptions,"limitations":["No automatic tax-loss carryforwards, capital structure forecast or terminal-value assumption.",
            "Source validity and forecast suitability require independent review. Not a published rating."]}

def main():
    import argparse
    from pathlib import Path
    from research import read
    from guardrail_engine import canonical
    from audit import reject_overwrite
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("snapshot","assumptions","out"): p.add_argument("--"+k,required=True)
    a=p.parse_args()
    try:
        reject_overwrite(a.out,a.snapshot,a.assumptions)
        result=calculate(read(a.snapshot),read(a.assumptions))
        target=Path(a.out)
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as f: f.write(canonical(result))
        return 0
    except (ValueError,TypeError,KeyError,AttributeError,OSError,OverflowError):
        print("Forecast blocked: invalid or unsupported assumptions")
        return 2

if __name__=="__main__":
    raise SystemExit(main())
