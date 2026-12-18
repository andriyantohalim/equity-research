"""Supplementary academic screens, never a rating or a calibrated probability."""
import math
from financial_analytics import finite,model,ratio,delta,total,sources

def sloan(r,p):
    # Sloan balance-sheet accrual measure; positive depreciation/amortization expense.
    def change(k): return delta(r.get(k),p.get(k))
    terms=(change("current_assets"),change("cash"),change("current_liabilities"),
           change("current_debt"),change("income_taxes_payable"),r.get("depreciation_amortization"))
    if not all(finite(x) for x in terms): return None
    ca,cash,cl,debt,tax,dep=terms
    assets=total(r.get("assets"),p.get("assets"))
    return ratio(ca-cash-cl+debt+tax-dep,assets/2 if assets is not None else None)

def zmijewski(r):
    c={"intercept":1,"roa":ratio(r.get("net_income"),r.get("assets")),
       "leverage":ratio(r.get("liabilities"),r.get("assets")),
       "current_ratio":ratio(r.get("current_assets"),r.get("current_liabilities"))}
    return model("zmijewski_approx",c,dict(zip(c,(-4.3,-4.5,5.7,-.004))),lambda x:"elevated_screen" if x>0 else "lower_screen",sources(r))

def dechow(components):
    keys=("rsst_accruals","change_receivables","change_inventory","soft_assets","change_cash_sales","change_roa","issuance")
    if not isinstance(components,dict) or set(components)!=set(keys): raise ValueError("Exact Dechow Model 1 components required")
    c={"intercept":1,**{k:components[k] for k in keys}}
    if c["issuance"] not in (0,1) or type(c["issuance"]) is not int: raise ValueError("Issuance must be 0 or 1")
    result=model("dechow_2011_m1",c,dict(zip(c,(-7.893,.790,2.518,1.191,1.979,.171,-.932,1.029))),lambda _: "uncalibrated")
    z=result["value"]
    probability=None if z is None else (1/(1+math.exp(-z)) if z>=0 else math.exp(z)/(1+math.exp(z)))
    result["model_implied_probability"]=probability
    result["f_score"]=None if probability is None else probability/.0037
    return result

def mohanram(metrics,medians):
    keys=("roa","cash_roa","roa_variance","sales_growth_variance","rd_intensity","capex_intensity","advertising_intensity")
    if set(metrics)!=set(keys) or set(medians)!=set(keys): raise ValueError("Exact comparable growth-universe metrics required")
    checks={}
    for k in keys:
        a,b=metrics[k],medians[k]
        checks[k]=(a<b if k.endswith("variance") else a>b) if finite(a) and finite(b) else None
    a,b=metrics["cash_roa"],metrics["roa"]
    checks["cash_exceeds_earnings"]=a>b if finite(a) and finite(b) else None
    known=sum(v is not None for v in checks.values())
    return {"value":sum(v is True for v in checks.values()) if known==8 else None,"known":known,"checks":checks}

def calculate(snapshot,request):
    from research import validate
    if validate(snapshot)["errors"]: raise ValueError("Invalid snapshot")
    if snapshot["security"].get("analytics_profile") not in ("public_manufacturing","private_manufacturing","nonmanufacturing"): raise ValueError("Unsupported profile")
    refs=request["source_ids"]
    if request["as_of"]!=snapshot["as_of"] or not isinstance(refs,list) or not refs or any(x not in {s["id"] for s in snapshot["sources"]} for x in refs) or not isinstance(request["basis_note"],str) or not request["basis_note"].strip(): raise ValueError("Source and date required")
    method=request["method"]
    if method=="dechow": out=dechow(request["components"])
    elif method=="mohanram": out=mohanram(request["metrics"],request["medians"])
    else: raise ValueError("Unsupported model")
    return {"as_of":snapshot["as_of"],"method":method,"source_ids":refs,"inputs":request,"result":out,
            "limitations":["Explicit derived inputs require independent verification against original definitions. Dechow is an uncalibrated screening score, not fraud evidence. Mohanram requires a contemporaneous low book-to-market industry cohort, not arbitrary peers."]}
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
        print("Academic model blocked");return 2
if __name__=="__main__": raise SystemExit(main())
