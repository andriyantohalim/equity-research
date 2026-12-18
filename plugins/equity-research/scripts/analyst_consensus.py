"""Analyze externally sourced comparable consensus observations; no scraping or rating."""
from statistics import median, mean, pstdev
from financial_analytics import finite, delta
from datetime import date

def calculate(snapshot, observations):
    from research import validate
    if validate(snapshot)["errors"]: raise ValueError("Invalid snapshot")
    if not isinstance(observations,list) or not observations: raise ValueError("Observations required")
    known={s["id"] for s in snapshot["sources"]}
    cutoff=date.fromisoformat(snapshot["as_of"])
    results=[]; previous={}
    for r in observations:
        day=date.fromisoformat(r["observed_on"]); horizon=date.fromisoformat(r["forecast_period_end"])
        refs=r["source_ids"]; values=r["estimates"]
        if day>cutoff or horizon<day or r["currency"]!=snapshot["security"]["currency"] or not refs or any(x not in known for x in refs):
            raise ValueError("Incompatible date, currency or sources")
        if r["metric"] not in ("eps","revenue","price_target") or not isinstance(values,list) or not values or any(not finite(v) for v in values):
            raise ValueError("Unsupported metric or estimates")
        if r["metric"]=="price_target" and any(v<=0 for v in values): raise ValueError("Invalid price target")
        if not isinstance(r.get("basis"),str) or not r["basis"].strip(): raise ValueError("Explicit forecast basis required")
        k=(r["metric"],r["forecast_period_end"],r["basis"])
        prior=previous.get(k)
        if prior and day<=date.fromisoformat(prior["observed_on"]): raise ValueError("Unsorted or duplicate observation")
        med=median(values)
        item={"observed_on":r["observed_on"],"forecast_period_end":r["forecast_period_end"],"metric":r["metric"],"basis":r["basis"],
              "count":len(values),"mean":mean(values),"median":med,"min":min(values),"max":max(values),"dispersion":pstdev(values) if len(values)>1 else None,
              "median_revision":delta(med,prior["median"]) if prior else None,
              "revision_source_ids":sorted(set(refs+prior["source_ids"])) if prior else [],"source_ids":refs}
        results.append(item);previous[k]=item
    return {"as_of":snapshot["as_of"],"observations":results,"limitations":["Supplied estimates only; verify provider, analyst duplication, accounting basis, sample composition and licensing. Revisions compare same metric, period and basis, not necessarily identical analysts. Price targets are opinions, not forecasts of realized return."]}

def main():
    import argparse
    from research import read,write
    from audit import reject_overwrite
    p=argparse.ArgumentParser()
    for k in ("input","observations","out"): p.add_argument("--"+k,required=True)
    a=p.parse_args()
    try:
        reject_overwrite(a.out,a.input,a.observations)
        write(a.out,calculate(read(a.input),read(a.observations)))
        return 0
    except (ValueError,KeyError,TypeError,OSError,AttributeError,OverflowError):
        print("Consensus blocked")
        return 2
if __name__=="__main__": raise SystemExit(main())
