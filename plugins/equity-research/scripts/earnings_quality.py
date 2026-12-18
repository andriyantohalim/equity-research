"""Beneish eight-variable M-score and explicitly defined cash-flow accruals."""
from financial_analytics import annual_rows, consecutive, delta, model, ratio, sources, total, run_cli

def beneish(r,p):
    def rr(k,den): return ratio(r.get(k),r.get(den))
    def pp(k,den): return ratio(p.get(k),p.get(den))
    def aq(x):
        tangible=total(x.get("current_assets"),x.get("ppe_net"))
        q=ratio(tangible,x.get("assets"))
        return None if q is None else 1-q
    def dep(x): return ratio(x.get("depreciation"),total(x.get("depreciation"),x.get("ppe_net")))
    def lev(x): return ratio(total(x.get("current_liabilities"),x.get("long_term_debt")),x.get("assets"))
    c={"intercept":1,"dsri":ratio(rr("receivables","revenue"),pp("receivables","revenue")),
       "gmi":ratio(pp("gross_profit","revenue"),rr("gross_profit","revenue")),
       "aqi":ratio(aq(r),aq(p)),"sgi":ratio(r.get("revenue"),p.get("revenue")),
       "depi":ratio(dep(p),dep(r)),"sgai":ratio(rr("sga","revenue"),pp("sga","revenue")),
       "lvgi":ratio(lev(r),lev(p)),"tata":ratio(delta(r.get("income_continuing_operations"),r.get("cfo")),r.get("assets"))}
    return model("beneish_8",c,dict(zip(c,(-4.84,.920,.528,.404,.892,.115,-.172,-.327,4.679))),lambda v:"elevated_screening_concern" if v> -2.22 else "lower_screening_concern",sources(r,p))

def accrual(r,p):
    a=total(r.get("assets"),p.get("assets"))
    return ratio(delta(r.get("net_income"),r.get("cfo")),a/2 if a is not None else None)

def calculate(snapshot):
    from academic_models import sloan
    rows=annual_rows(snapshot)
    profile=snapshot["security"].get("analytics_profile","unknown")
    out=[]
    for i,r in enumerate(rows):
        p=rows[i-1] if i and consecutive(r,rows[i-1]) else {}
        eligible=profile in ("public_manufacturing","private_manufacturing","nonmanufacturing")
        out.append({"period_end":r["period_end"],"beneish":beneish(r,p) if eligible and p else
                    {"model":"beneish_8","status":"not_applicable" if not eligible else "unavailable","value":None,"classification":None},
                    "cash_flow_accrual_ratio":accrual(r,p) if eligible and p else None,
                    "sloan_balance_sheet_accrual_ratio":sloan(r,p) if eligible and p else None,
                    "cash_conversion":ratio(r.get("cfo"),r.get("net_income")) if eligible else None,
                    "source_ids":sources(r,p)})
    return {"as_of":snapshot["as_of"],"periods":out,"limitations":["Beneish is a screening model, not proof of fraud. The cash-flow accrual proxy uses net income minus CFO over average assets; not the original balance-sheet Sloan measure. Investigate accounting changes and nonrecurring items."]}

if __name__=="__main__":
    raise SystemExit(run_cli(calculate))
