"""Transparent illustrative US growth/inflation regime, not an official recession model."""
import argparse
import json
from pathlib import Path
from macro_data import snapshot,timestamp,day

def yoy(rows,series,year_month):
    y,m=map(int,year_month.split("-"))
    latest=[r for r in rows if r["series"]==series and r["period"][:7]==year_month]
    prior=[r for r in rows if r["series"]==series and r["period"][:7]==f"{y-1:04d}-{m:02d}"]
    if len(latest)!=1 or len(prior)!=1 or min(latest[0]["value"],prior[0]["value"])<=0:
        return None
    return 100*(latest[0]["value"]/prior[0]["value"]-1)

def classify(payload):
    rows=snapshot(payload)
    at=timestamp(payload["as_of"])
    def latest(series):
        return max((r["period"][:7] for r in rows if r["series"]==series),default=None)
    gp,ip=latest("GDPC1"),latest("PCEPILFE")
    g=yoy(rows,"GDPC1",gp) if gp else None
    inflation=yoy(rows,"PCEPILFE",ip) if ip else None
    def prior_month(p,n):
        y,m=map(int,p.split("-"));i=y*12+m-1-n
        return f"{i//12:04d}-{i%12+1:02d}"
    previous=yoy(rows,"PCEPILFE",prior_month(ip,3)) if ip else None
    stale=(not gp or not ip or (at.date()-day(gp+"-01")).days>185 or (at.date()-day(ip+"-01")).days>95)
    regime="unknown"
    if not stale and None not in (g,inflation,previous):
        if g<=0:
            regime="stagflation_like" if inflation>2 else "contraction_like"
        elif inflation>2 and inflation<previous:
            regime="expansion_disinflation"
        elif inflation>2:
            regime="expansion_elevated_inflation"
        else:
            regime="expansion_low_inflation"
    return {"as_of":payload["as_of"],"regime":regime,"real_gdp_yoy_percent":g,"core_pce_yoy_percent":inflation,"core_pce_yoy_three_months_prior":previous,"gdp_period":gp,"pce_period":ip,"stale":stale,"method":"Illustrative GDP YoY >0 and core PCE YoY >2% with three-month trend; not NBER recession or Fed target measure, no predictive validation."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",required=True);p.add_argument("--out",required=True)
    a=p.parse_args()
    Path(a.out).write_text(json.dumps(classify(json.loads(Path(a.input).read_text(encoding="utf-8"))),indent=2,allow_nan=False),encoding="utf-8")

if __name__=="__main__":
    main()
