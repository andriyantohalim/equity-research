"""Piotroski F-score and explicit coverage-aware research scorecard."""
from financial_analytics import annual_rows, consecutive, finite, ratio, sources, run_cli

def compare(a,b,op):
    return op(a,b) if finite(a) and finite(b) else None

def piotroski(r,p):
    def rratio(x,n,d): return ratio(x.get(n),x.get(d))
    def gt(a,b): return compare(a,b,lambda x,y:x>y)
    def lt(a,b): return compare(a,b,lambda x,y:x<y)
    roa=ratio(r.get("net_income"),p.get("assets"))
    # Both ROAs use beginning-of-year assets; prior year needs its own opening assets.
    proa=ratio(p.get("net_income"),p.get("opening_assets"))
    def average(a,b): return (a+b)/2 if finite(a) and finite(b) else None
    leverage=lambda x,opening:ratio(x.get("long_term_debt"),average(x.get("assets"),opening))
    c={"positive_roa":gt(roa,0),"positive_cfo":gt(r.get("cfo"),0),
       "improving_roa":gt(roa,proa),"cash_exceeds_income":gt(r.get("cfo"),r.get("net_income")),
       "lower_leverage":lt(leverage(r,p.get("assets")),leverage(p,p.get("opening_assets"))),
       "improving_liquidity":gt(rratio(r,"current_assets","current_liabilities"),rratio(p,"current_assets","current_liabilities")),
       "no_equity_issuance":compare(r.get("shares_issued"),0,lambda x,y:x==y),
       "improving_gross_margin":gt(rratio(r,"gross_profit","revenue"),rratio(p,"gross_profit","revenue")),
       "improving_turnover":gt(ratio(r.get("revenue"),average(r.get("assets"),p.get("assets"))),ratio(p.get("revenue"),average(p.get("assets"),p.get("opening_assets"))))}
    passed=sum(v is True for v in c.values())
    known=sum(v is not None for v in c.values())
    return {"value":passed if known==9 else None,"passed":passed,"known":known,"possible":9,
            "status":"computed" if known==9 else "partial","checks":c,"source_ids":sources(r,p)}

def dimension(checks):
    known=sum(v is not None for v in checks.values())
    passed=sum(v is True for v in checks.values())
    return {"score":100*passed/known if known==len(checks) and known else None,
            "passed":passed,"known":known,"possible":len(checks),"checks":checks}

def calculate(snapshot):
    rows=annual_rows(snapshot)
    profile=snapshot["security"].get("analytics_profile","unknown")
    if profile not in ("public_manufacturing","private_manufacturing","nonmanufacturing"):
        return {"as_of":snapshot["as_of"],"status":"not_applicable","periods":[]}
    from dividend_metrics import calculate as dividend_metrics
    capital={x["period_end"]:x for x in dividend_metrics(snapshot)["capital"] if x["period_type"]=="annual"}
    out=[]
    for i,r in enumerate(rows):
        p=dict(rows[i-1]) if i and consecutive(r,rows[i-1]) else {}
        if i>=2 and p and consecutive(p,rows[i-2]):
            p["opening_assets"]=rows[i-2].get("assets")
            p["supporting_source_ids"]=sources(p,rows[i-2])
        f=piotroski(r,p)
        c=f["checks"]
        dims={"profitability":dimension({k:c[k] for k in ("positive_roa","improving_roa","improving_gross_margin")}),
              "financial_health":dimension({k:c[k] for k in ("lower_leverage","improving_liquidity")}),
              "earnings_quality":dimension({k:c[k] for k in ("positive_cfo","cash_exceeds_income")}),
              "capital_efficiency":dimension({"improving_turnover":c["improving_turnover"]}),
              "capital_allocation":dimension({"no_equity_issuance":c["no_equity_issuance"]})}
        dims["growth"]=dimension({"revenue_growth":compare(r.get("revenue"),p.get("revenue"),lambda a,b:a>b),
                                  "earnings_growth":compare(r.get("net_income"),p.get("net_income"),lambda a,b:a>b)})
        div=capital.get(r["period_end"],{})
        paid=div.get("common_dividends_paid")
        dims["income"]=dimension({"cash_dividend_covered_by_earnings":compare(div.get("earnings_payout"),1,lambda a,b:a<=b) if finite(paid) and paid>0 else None,
                                  "cash_dividend_covered_by_fcf":compare(div.get("fcf_coverage"),1,lambda a,b:a>=b) if finite(paid) and paid>0 else None})
        out.append({"period_end":r["period_end"],"piotroski":f,"dimensions":dims,"source_ids":sorted(set(sources(r,p)+div.get("source_ids",[])))})
    return {"as_of":snapshot["as_of"],"status":"computed" if out else "unavailable","periods":out,
            "limitations":["Directional diagnostic checks, not peer-normalized scores. No aggregate rating; missing or non-applicable dimensions remain null. Piotroski was designed for high book-to-market firms."]}

if __name__=="__main__":
    raise SystemExit(run_cli(calculate))
