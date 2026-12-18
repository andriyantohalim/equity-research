"""Fixed, explicitly fictional qualification fixtures. No network or current date."""
import argparse
import copy
from pathlib import Path
from runtime_profile import ROOT
from research import read,validate
from guardrail_engine import digest
import json

CASES=("full","minimal","loss_making","financial_sector","missing_data","conflicting_data",
       "corporate_actions","market_stress","stale_data","provider_denied")

def fixture(case):
    if case not in CASES:raise ValueError("Unknown synthetic case")
    path=ROOT/"examples"/("synthetic.json" if case=="minimal" else "synthetic_full.json")
    d=read(path)
    if d.get("synthetic") is not True:raise ValueError("Expected synthetic fixture")
    reference=None
    sidecar={}
    if case=="loss_making":
        for row in d["financials"]:
            row["net_income"]=-abs(row["net_income"])
            row["eps"]=-abs(row["eps"])
    elif case=="financial_sector":
        d["security"]["analytics_profile"]="financial"
    elif case=="missing_data":
        d["financials"][-1]["revenue"]=None
        d["prices"]=[]
        d["valuation"]=[]
    elif case=="conflicting_data":
        reference=copy.deepcopy(d)
        reference["financials"][0]["revenue"]+=25
    elif case=="corporate_actions":
        # Already-normalized synthetic split-adjusted series, not a real split.
        d["price_basis"]="split_adjusted"
        for row in d["prices"]:
            for key in ("open","high","low","close"):row[key]/=2
            row["volume"]*=2
        sidecar={"synthetic_actions":[{"kind":"split","ratio":2,"date":d["prices"][300]["date"]},
                  {"kind":"dividend","amount":0.5,"date":d["prices"][500]["date"]}],
                 "volume_convention":"split_adjusted_shares","scope":"Synthetic action metadata; no real corporate event."}
    elif case=="market_stress":
        for row in d["prices"][-100:]:
            for key in ("open","high","low","close"):row[key]*=0.5
    elif case=="stale_data":
        d["prices"]=d["prices"][:-30]
    elif case=="provider_denied":
        d["prices"]=[]
        d["valuation"]=[]
        sidecar={"synthetic_provider_outcome":"access_denied"}
    if validate(d)["errors"] or (reference is not None and validate(reference)["errors"]):
        raise ValueError("Fixture invalid")
    return {"case":case,"snapshot":d,"snapshot_sha256":digest(d),"reference":reference,
            "sidecar":sidecar,"synthetic":True}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--case",choices=CASES,required=True);p.add_argument("--out",required=True)
    a=p.parse_args()
    try:
        with Path(a.out).open("x",encoding="utf-8") as f:json.dump(fixture(a.case),f,indent=2,allow_nan=False)
        return 0
    except (ValueError,KeyError,TypeError,OSError):return 2
if __name__=="__main__":raise SystemExit(main())
