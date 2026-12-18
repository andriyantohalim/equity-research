"""Conservative synthetic local runtime ceilings, not hardware-independent SLAs."""
import argparse
import json
import math
from pathlib import Path
import statistics

# Seconds; generous initial ceilings pending multi-platform calibration.
BUDGETS={"validation":5,"fundamentals":5,"technical":5,"valuation":5,"report_model":20}

def assess(data):
    if data.get("synthetic") is not True or data.get("iterations")!=3 or set(data.get("phases",{}))!=set(BUDGETS):
        raise ValueError("Matching three-iteration synthetic benchmark required")
    results={}
    for phase,ceiling in BUDGETS.items():
        row=data["phases"][phase];samples=row["samples_seconds"]
        if not isinstance(samples,list) or len(samples)!=3 or any(type(v) not in (int,float) or not math.isfinite(v) or v<0 for v in samples):
            raise ValueError("Invalid timing samples")
        median=statistics.median(samples);maximum=max(samples)
        if row["median_seconds"]!=median or row["max_seconds"]!=maximum:raise ValueError("Inconsistent timing statistics")
        results[phase]={"median_seconds":median,"max_seconds":maximum,"median_budget_seconds":ceiling,
                        "max_budget_seconds":ceiling*3,"status":"pass" if median<=ceiling and maximum<=ceiling*3 else "fail"}
    return {"status":"pass" if all(r["status"]=="pass" for r in results.values()) else "blocked",
            "phases":results,"scope":"Synthetic local compute only; initial conservative ceilings, not user-facing latency guarantees."}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--input",required=True);p.add_argument("--out",required=True);a=p.parse_args()
    try:
        result=assess(json.loads(Path(a.input).read_text(encoding="utf-8")))
        with Path(a.out).open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
        return 0 if result["status"]=="pass" else 2
    except (OSError,ValueError,KeyError,TypeError):return 2
if __name__=="__main__":raise SystemExit(main())
