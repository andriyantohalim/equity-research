"""Execute the existing real-equity suite on authorized frozen local snapshots.

No fetching, no generated review judgments, no synthetic data accepted in live mode.
Reports remain local; missing inputs and render failures remain explicit.
"""
import argparse
from pathlib import Path
import re
from benchmark import SUITE,read as read_suite,template,score
from research import read,write,validate
from guardrail_engine import digest

def run(suite,revision,as_of,inputs,out,*,render=None):
    if not re.fullmatch(r"[0-9a-f]{40}",revision):
        raise ValueError("Exact git revision required")
    record=template(suite,revision,as_of)
    inputs=Path(inputs).resolve()
    out=Path(out).resolve()
    if out==inputs or out.is_relative_to(inputs) or inputs.is_relative_to(out):
        raise ValueError("Use disjoint input and output directories")
    if out.exists():
        raise ValueError("Use a new output directory")
    out.mkdir(parents=True)
    if render is None:
        from render import reports
        render=reports
    results=[]
    for row in record["results"]:
        ticker=row["ticker"]
        if not re.fullmatch(r"[A-Z0-9.-]{1,24}",ticker) or ticker in (".",".."):
            raise ValueError("Unsafe suite ticker")
        source=inputs/(ticker+".json")
        status="missing_snapshot"; detail=None
        if source.is_file() and not source.is_symlink():
            try:
                d=read(source)
                if d.get("synthetic") is True or d["security"]["ticker"]!=ticker or d["as_of"]!=as_of:
                    raise ValueError("Synthetic or mismatched identity/cutoff")
                if validate(d)["errors"]:
                    raise ValueError("Invalid canonical input")
                row["snapshot_sha256"]=digest(d)
                from research_completion import assess
                completion=assess(d)
                result=render(d,out/ticker,["pdf","html","xlsx","docx","pptx"])
                if result["errors"]:
                    status="render_failed"
                else:
                    from verify_reports import verify_directory
                    verified=verify_directory(out/ticker)
                    if verified["rating"]!="NO_RATING":
                        raise ValueError("Research-only boundary")
                    status="awaiting_independent_review"
                    detail={"readiness":completion["readiness"],"formats":verified["formats"]}
            except (ValueError,KeyError,TypeError,OSError,AttributeError,ImportError,OverflowError):
                status="blocked_input_or_artifact"
        results.append({"ticker":ticker,"status":status,"detail":detail})
    write(out/"benchmark-run.json",record)
    write(out/"benchmark-score.json",score(suite,record))
    summary={"revision":revision,"as_of":as_of,"status":"blocked",
             "cases":results,"independent_review":"not_performed",
             "scope":"Local execution only; no live acquisition or independent source qualification."}
    write(out/"execution.json",summary)
    return summary

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("revision","as-of","inputs","out"):
        p.add_argument("--"+key,required=True)
    a=p.parse_args()
    try:
        run(read_suite(SUITE),a.revision,a.as_of,a.inputs,a.out)
    except (ValueError,OSError,KeyError,TypeError):
        return 2
    return 2  # independent review is always outstanding

if __name__=="__main__":raise SystemExit(main())
