"""Three separately supplied frozen input inventories; actual acquisition/host review external."""
import argparse
from pathlib import Path
from benchmark import SUITE,read as read_suite
from benchmark_execute import run as execute
from research import read,write
from source_reconciliation import compare

def run(suite,revision,as_of,inputs,out,*,executor=execute):
    if len(inputs)!=3:raise ValueError("Exactly three input directories required")
    paths=[Path(x).resolve() for x in inputs];out=Path(out).resolve()
    all_paths=paths+[out]
    if any(a==b or a.is_relative_to(b) or b.is_relative_to(a) for i,a in enumerate(all_paths) for b in all_paths[i+1:]):
        raise ValueError("Use four disjoint directories")
    if out.exists() or not all(x.is_dir() for x in paths):raise ValueError("Existing input directories and new output required")
    summaries=[executor(suite,revision,as_of,path,out/f"run-{i+1}") for i,path in enumerate(paths)]
    tickers=[c["ticker"] for c in suite["cases"]]
    rows=[]
    for ticker in tickers:
        statuses=[next(r["status"] for r in s["cases"] if r["ticker"]==ticker) for s in summaries]
        row={"ticker":ticker,"run_statuses":statuses,"comparison":"blocked"}
        if all(x=="awaiting_independent_review" for x in statuses):
            try:
                datasets=[read(path/(ticker+".json")) for path in paths]
                checks=[compare(datasets[0],d) for d in datasets[1:]]
                row["comparison"]="consistent" if all(x["status"]=="consistent" for x in checks) else "mismatch"
                row["comparisons"]=checks
            except (ValueError,TypeError,KeyError,OSError):row["comparison"]="blocked"
        rows.append(row)
    result={"revision":revision,"as_of":as_of,"status":"blocked","cases":rows,"independent_review":"not_performed",
            "scope":"Frozen input and rendering repeatability only; no actual live acquisition or host qualification."}
    write(out/"repeated-benchmark.json",result)
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("revision","as-of","out"):p.add_argument("--"+name,required=True)
    p.add_argument("--inputs",nargs=3,required=True);a=p.parse_args()
    run(read_suite(SUITE),a.revision,a.as_of,a.inputs,a.out)
    return 2
if __name__=="__main__":raise SystemExit(main())
