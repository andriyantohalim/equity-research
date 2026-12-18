"""Measure local deterministic runtime and optional caller-reported host usage.

No model calls, pricing lookup, credential access or estimates of missing token counts.
"""
import argparse
from decimal import Decimal,InvalidOperation
import json
import math
import platform
import statistics
from pathlib import Path
from time import perf_counter
from guardrail_engine import digest
from research import read,validate,fundamentals,technical,valuation
from report_model import build_report

def usage(record):
    if record is None:return {"status":"unavailable","tokens":None,"estimated_cost":None}
    if not isinstance(record,dict) or not isinstance(record.get("model"),str) or not record["model"].strip():
        raise ValueError("Declared model required")
    counts={}
    for k in ("input_tokens","output_tokens"):
        n=record.get(k)
        if type(n) is not int or not 0<=n<=10**10:raise ValueError("Invalid observed token counter")
        counts[k]=n
    result={"status":"caller_reported","model":record["model"],"tokens":counts,
            "estimated_cost":None,"limitations":"Counts are caller-reported, not authenticated provider billing."}
    rates=record.get("rates")
    if rates is not None:
        if not isinstance(rates,dict) or not isinstance(rates.get("currency"),str) or len(rates["currency"])!=3 or not rates["currency"].isupper():
            raise ValueError("Explicit currency and rates required")
        def rate(k):
            try:v=Decimal(str(rates[k]))
            except (InvalidOperation,KeyError):raise ValueError("Invalid rate") from None
            if not v.is_finite() or not 0<=v<=1000000:raise ValueError("Invalid rate")
            return v
        cost=sum(Decimal(counts[k+"_tokens"])*rate(k+"_per_million")/1000000 for k in ("input","output"))
        result["estimated_cost"]={"currency":rates["currency"],"amount":str(cost),
            "basis":"Caller-supplied flat rates; excludes caching, reasoning surcharges, tools, taxes and subscriptions unless reflected in rates."}
    return result

def measure(d,iterations=3,*,clock=perf_counter):
    if type(iterations) is not int or not 1<=iterations<=20:raise ValueError("Iterations must be 1 to 20")
    if validate(d)["errors"]:raise ValueError("Invalid snapshot")
    phases={"validation":validate,"fundamentals":fundamentals,"technical":technical,
            "valuation":valuation,"report_model":build_report}
    rows={}
    for name,fn in phases.items():
        samples=[]
        for _ in range(iterations):
            start=clock();fn(d);elapsed=clock()-start
            if not math.isfinite(elapsed) or elapsed<0:raise ValueError("Invalid elapsed time")
            samples.append(elapsed)
        rows[name]={"samples_seconds":samples,"median_seconds":statistics.median(samples),
                    "max_seconds":max(samples)}
    return {"version":1,"snapshot_sha256":digest(d),"synthetic":d.get("synthetic",False),
            "python":platform.python_version(),"platform":platform.system(),"architecture":platform.machine(),
            "iterations":iterations,"phases":rows,"host_usage":usage(None),
            "scope":"Local wall-clock samples only; excludes market retrieval, host latency and actual artifact rendering."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",required=True);p.add_argument("--iterations",type=int,default=3)
    p.add_argument("--usage");p.add_argument("--out")
    a=p.parse_args()
    try:
        result=measure(read(a.input),a.iterations)
        if a.usage:result["host_usage"]=usage(read(a.usage))
        output=json.dumps(result,indent=2,allow_nan=False)
        if a.out:
            with Path(a.out).open("x",encoding="utf-8") as f:f.write(output+"\n")
        print(output)
        return 0
    except (ValueError,KeyError,TypeError,OSError,AttributeError):return 2
if __name__=="__main__":raise SystemExit(main())
