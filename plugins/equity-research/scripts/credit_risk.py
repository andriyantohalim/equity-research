"""Conditional liquidity stress and Merton-style distance to default."""
import math
from financial_analytics import finite, ratio

def merton(asset_value,asset_volatility,debt_threshold,risk_free_rate,horizon_years):
    vals=(asset_value,asset_volatility,debt_threshold,risk_free_rate,horizon_years)
    if not all(finite(x) for x in vals) or min(asset_value,asset_volatility,debt_threshold,horizon_years)<=0:
        raise ValueError("Positive asset value, volatility, default threshold and horizon required")
    dd=(math.log(asset_value/debt_threshold)+(risk_free_rate-.5*asset_volatility**2)*horizon_years)/(asset_volatility*math.sqrt(horizon_years))
    if not finite(dd): raise ValueError("Invalid distance")
    return {"distance_to_default_risk_neutral":dd,"risk_neutral_model_probability":.5*math.erfc(dd/math.sqrt(2))}

def liquidity_stress(cash,available_committed_facilities,mandatory_debt_maturities,other_cash_outflows,stressed_operating_cash_flow):
    xs=(cash,available_committed_facilities,mandatory_debt_maturities,other_cash_outflows,stressed_operating_cash_flow)
    if not all(finite(v) for v in xs) or min(xs[:4])<0: raise ValueError("Explicit nonnegative liquidity inputs required")
    resources=cash+available_committed_facilities+stressed_operating_cash_flow
    needs=mandatory_debt_maturities+other_cash_outflows
    return {"resources":resources,"cash_needs":needs,"surplus_or_shortfall":resources-needs,"coverage":ratio(resources,needs)}

def calculate(snapshot,request):
    from research import validate
    if validate(snapshot)["errors"]: raise ValueError("Invalid snapshot")
    if snapshot["security"].get("analytics_profile") not in ("public_manufacturing","private_manufacturing","nonmanufacturing"):
        raise ValueError("Corporate model not applicable")
    if request["as_of"]!=snapshot["as_of"] or request["currency"]!=snapshot["security"]["currency"]: raise ValueError("Incompatible basis")
    refs=request["source_ids"]
    if not isinstance(refs,list) or not refs or any(x not in {s["id"] for s in snapshot["sources"]} for x in refs) or not isinstance(request["assumption_note"],str) or not request["assumption_note"].strip(): raise ValueError("Source IDs and assumptions required")
    method=request["method"]
    methods={"merton":merton,"liquidity_stress":liquidity_stress}
    if method not in methods: raise ValueError("Unsupported method")
    return {"as_of":snapshot["as_of"],"method":method,"inputs":request,"result":methods[method](**request["inputs"]),"source_ids":refs,
            "limitations":["Conditional model only. Merton requires independently estimated market asset value and volatility, not book assets or equity volatility. Risk-neutral probability is not a calibrated physical default probability. Stress assumes compatible horizon, facilities actually drawable and no double counting."]}

def main():
    import argparse
    from research import read,write
    from audit import reject_overwrite
    p=argparse.ArgumentParser()
    for k in ("input","assumptions","out"): p.add_argument("--"+k,required=True)
    a=p.parse_args()
    try:
        reject_overwrite(a.out,a.input,a.assumptions);write(a.out,calculate(read(a.input),read(a.assumptions)));return 0
    except (ValueError,TypeError,KeyError,AttributeError,OSError,OverflowError):
        print("Credit analysis blocked");return 2
if __name__=="__main__": raise SystemExit(main())
