"""Generate reproducible synthetic multi-format reports; never use live data."""
import argparse
import json
from audit import sha_file
from guardrail_engine import digest
from pathlib import Path
from research import read
from render import FORMATS,reports
from verify_reports import verify_directory

ROOT=Path(__file__).resolve().parents[1]

SAMPLES=("synthetic","competitive-synthetic","report-v3-synthetic")

def generate(out, selected=None):
    selected=list(SAMPLES if selected is None else selected)
    if not selected or len(set(selected))!=len(selected) or any(n not in SAMPLES for n in selected):
        raise ValueError("Select unique built-in sample names")
    out=Path(out).resolve()
    if out.exists():
        raise ValueError("Choose a new output directory")
    out.mkdir(parents=True)
    rows=[]
    for name in selected:
        d=read(ROOT/"examples"/(name+".json"))
        if d.get("synthetic") is not True:
            raise ValueError("Only explicitly synthetic fixtures are allowed")
        folder=out/name
        result=reports(d,folder,FORMATS)
        if result["errors"] or result["rating"]!="NO_RATING":
            raise ValueError("Synthetic report generation failed: "+str(result["errors"]))
        verified=verify_directory(folder)
        if verified["rating"]!="NO_RATING" or set(verified["formats"])!=set(FORMATS):
            raise ValueError("Sample verification incomplete")
        rows.append({"sample":name,"snapshot_sha256":digest(d),
                     "audit_sha256":sha_file(folder/"research-audit.json"),
                     "formats":sorted(verified["formats"]),"rating":"NO_RATING"})
    result={"version":1,"synthetic":True,"status":"structural_pass","samples":rows,
            "scope":"Fictional examples; no live financial or independent visual qualification."}
    with (out/"sample-index.json").open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",required=True)
    parser.add_argument("--sample",choices=SAMPLES,action="append")
    args=parser.parse_args()
    try:
        generate(args.out,args.sample)
    except (ValueError,OSError,KeyError,TypeError,ImportError):
        print("Sample generation blocked; inspect the local output, do not deliver partial files.")
        return 2
    return 0

if __name__=="__main__":
    raise SystemExit(main())
