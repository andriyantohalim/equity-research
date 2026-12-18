"""Supplementary sector valuation calculators; no publication or rating authority."""
import math

def numeric(x):
    if type(x) not in (float,int) or not math.isfinite(x):
        raise ValueError("Finite numeric value required")
    return x

def positive(x):
    x=numeric(x)
    if x<=0: raise ValueError("Positive value required")
    return x

def nonnegative(x):
    x=numeric(x)
    if x<0: raise ValueError("Nonnegative value required")
    return x

def discount_inputs(rate,growth):
    r,g=numeric(rate),numeric(growth)
    if not 0<r<1 or not -1<g<r or r-g<.015:
        raise ValueError("Unsupported discount rate or terminal spread")
    return r,g

def equity_dcf(flows,cost_of_equity,terminal_growth,shares):
    """FCFE or dividends (aggregate equity cash flow, not per share)."""
    r,g=discount_inputs(cost_of_equity,terminal_growth)
    if not isinstance(flows,list) or not 1<=len(flows)<=10:
        raise ValueError("Explicit forecast horizon must be 1–10 years")
    flows=[numeric(x) for x in flows]
    if flows[-1]<=0:
        raise ValueError("Positive sustainable terminal flow required")
    pv=sum(x/(1+r)**i for i,x in enumerate(flows,1))
    tv=flows[-1]*(1+g)/(r-g)
    pvtv=tv/(1+r)**len(flows)
    equity=pv+pvtv
    return {"pv_explicit":pv,"pv_terminal":pvtv,"equity_value":equity,"per_share":equity/positive(shares)}

def dividends(dividends,cost_of_equity,terminal_growth,shares):
    if not isinstance(dividends,list):
        raise ValueError("Dividend schedule required")
    return equity_dcf([nonnegative(x) for x in dividends],cost_of_equity,terminal_growth,shares)

def residual_income(opening_common_equity,years,cost_of_equity,terminal_growth,shares):
    """Bank common equity residual income with explicit clean-surplus evolution."""
    book=positive(opening_common_equity)
    opening=book
    r,g=discount_inputs(cost_of_equity,terminal_growth)
    if not isinstance(years,list) or not 1<=len(years)<=10:
        raise ValueError("Explicit income/dividend schedule required")
    schedule=[]
    for i,row in enumerate(years,1):
        earnings=numeric(row["net_income_common"])
        payout=nonnegative(row["dividends_common"])
        ri=earnings-r*book
        closing=book+earnings-payout
        positive(closing)
        schedule.append({"year":i,"opening_book":book,"net_income":earnings,"dividends":payout,
                         "residual_income":ri,"closing_book":closing,"pv_residual_income":ri/(1+r)**i})
        book=closing
    terminal=schedule[-1]["residual_income"]*(1+g)/(r-g)/(1+r)**len(schedule)
    equity=opening+sum(x["pv_residual_income"] for x in schedule)+terminal
    return {"schedule":schedule,"pv_terminal_residual":terminal,"equity_value":equity,"per_share":equity/positive(shares)}

def affo(annual_affo,benchmark_multiple,shares):
    equity=positive(annual_affo)*positive(benchmark_multiple)
    return {"equity_value":equity,"per_share":equity/positive(shares)}

def nav(asset_values,liabilities,other_claims,shares):
    if not isinstance(asset_values,list) or not asset_values:
        raise ValueError("Explicit asset valuations required")
    equity=sum(nonnegative(x) for x in asset_values)-nonnegative(liabilities)-nonnegative(other_claims)
    return {"equity_value":equity,"per_share":equity/positive(shares)}

def sotp(segments,cash,debt,other_claims,corporate_cost_pv,shares):
    if not isinstance(segments,list) or not segments:
        raise ValueError("Explicit non-overlapping segment enterprise values required")
    names=[x["name"] for x in segments]
    if any(not isinstance(n,str) or not n.strip() for n in names) or len(set(names))!=len(names):
        raise ValueError("Unique segment names required")
    ev=sum(nonnegative(x["enterprise_value"]) for x in segments)-nonnegative(corporate_cost_pv)
    equity=ev+nonnegative(cash)-nonnegative(debt)-nonnegative(other_claims)
    return {"enterprise_value":ev,"equity_value":equity,"per_share":equity/positive(shares)}

METHODS={"fcfe":equity_dcf,"ddm":dividends,"residual_income":residual_income,"affo_multiple":affo,"nav":nav,"sotp":sotp}

def calculate(snapshot,request):
    from research import validate
    if validate(snapshot)["errors"]:
        raise ValueError("Invalid research snapshot")
    if request.get("as_of")!=snapshot["as_of"] or request.get("currency")!=snapshot["security"]["currency"]:
        raise ValueError("Date or currency mismatch")
    known={s["id"] for s in snapshot["sources"]}
    refs=request.get("source_ids")
    rationale=request.get("rationale")
    if not isinstance(refs,list) or not refs or any(not isinstance(x,str) or x not in known for x in refs) or not isinstance(rationale,str) or not rationale.strip():
        raise ValueError("Sourced applicability rationale required")
    method=request["method"]
    if method not in METHODS:
        raise ValueError("Unsupported method")
    result=METHODS[method](**request["inputs"])
    if not math.isfinite(result["per_share"]) or result["per_share"]<0:
        raise ValueError("Negative or nonfinite estimate unsuitable")
    return {"status":"exploratory","rating":"NO_RATING","method":method,"currency":request["currency"],"as_of":request["as_of"],
            "inputs":request,"result":result,"source_ids":refs,
            "limitations":["Not eligible for the current operating-company FCFF publication policy.",
            "Verify sector-specific capital, accounting, distributions, clean surplus, asset appraisals and benchmark comparability independently."]}

def main():
    import argparse
    from pathlib import Path
    from research import read
    from audit import reject_overwrite
    from guardrail_engine import canonical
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
        print("Sector valuation blocked")
        return 2

if __name__=="__main__":
    raise SystemExit(main())
