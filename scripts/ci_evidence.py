"""Collect bounded, path-free synthetic CI evidence without raw logs or reports."""
import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path
from qualification_manifest import checks,fingerprint,complete
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"plugins/equity-research/scripts"))
from coverage_gate import assess as coverage_assess
from coverage_gaps import summarize as coverage_gaps
from performance_budget import assess as performance_assess

def read(work,name):
    path=work/name
    if path.is_symlink() or not path.is_file() or path.stat().st_size>20_000_000:raise ValueError("Missing or oversized evidence")
    return json.loads(path.read_text(encoding="utf-8"))

def collect(work):
    work=Path(work)
    result={"version":1,"status":"incomplete","missing":[],"scope":"Local CI synthetic observations, not release approval or host acceptance."}
    try:
        record=read(work,"regression.json")
        if not re.fullmatch(r"[0-9a-f]{40}",record["revision"]) or not re.fullmatch(r"3\.(11|12)\.\d+",record["python"]):raise ValueError("Invalid revision or Python")
        version=".".join(record["python"].split(".")[:2])
        known={c["id"]:c for c in checks(version)}
        rows=[]
        for row in record["checks"]:
            spec=known[row["id"]]
            if row["command"]!=spec["command"] or row["status"] not in ("pass","fail") or type(row["skipped"]) is not bool:raise ValueError("Invalid check")
            elapsed=row["seconds"]
            if type(elapsed) not in (int,float) or not math.isfinite(elapsed) or elapsed<0:raise ValueError("Invalid timing")
            code=row["exit_code"]
            if code is not None and type(code) is not int:raise ValueError("Invalid exit code")
            rows.append({"id":spec["id"],"status":row["status"],"exit_code":code,"skipped":row["skipped"],"seconds":elapsed})
        result["regression"]={"revision":record["revision"],"python":record["python"],"manifest_sha256":fingerprint(version),
                              "status":"pass" if complete(record) and record.get("clean_checkout") is True and record.get("status")=="pass" else "fail","checks":rows}
    except (OSError,ValueError,KeyError,TypeError,AttributeError):result["missing"].append("regression")
    try:
        data=read(work,"coverage.json")
        known={x.name for x in (ROOT/"plugins/equity-research/scripts").glob("*.py")}
        if any(path.replace("\\","/").rsplit("/",1)[-1] not in known for path in data["files"]):raise ValueError("Unexpected coverage source")
        # Only known module names, numeric summaries and missing locations.
        clean={"meta":{"branch_coverage":data["meta"]["branch_coverage"]},"files":{}}
        for path,row in data["files"].items():
            name=path.replace("\\","/").rsplit("/",1)[-1]
            if name in clean["files"]:raise ValueError("Duplicate coverage module")
            summary={k:row["summary"][k] for k in ("covered_lines","num_statements","covered_branches","num_branches")}
            missing=row.get("missing_lines",[]);branches=row.get("missing_branches",[])
            if not all(type(n) is int for n in missing) or not all(isinstance(a,list) and len(a)==2 and all(type(n) is int for n in a) for a in branches):raise ValueError("Invalid coverage locations")
            clean["files"][name]={"summary":summary,"missing_lines":missing,"missing_branches":branches}
        result["coverage"]=coverage_assess(clean)
        result["coverage_gaps"]=coverage_gaps(clean)
        result["coverage_sha256"]=hashlib.sha256((work/"coverage.json").read_bytes()).hexdigest()
    except (OSError,ValueError,KeyError,TypeError,AttributeError):result["missing"].append("coverage")
    try:result["performance"]=performance_assess(read(work,"performance.json"))
    except (OSError,ValueError,KeyError,TypeError,AttributeError):result["missing"].append("performance")
    try:
        d=read(work,"report-reproducibility.json");formats=("pdf","docx","xlsx","pptx","html")
        if set(d["formats"])!={"scoped","diagnostic"} or any(set(d["formats"][m])!=set(formats) for m in d["formats"]):raise ValueError("Incomplete format matrix")
        rows={}
        for mode in ("scoped","diagnostic"):
            rows[mode]={}
            for fmt in formats:
                row=d["formats"][mode][fmt]
                if any(not re.fullmatch(r"[0-9a-f]{64}",row[k]) for k in ("first","second")):raise ValueError("Invalid artifact hash")
                rows[mode][fmt]={"first":row["first"],"second":row["second"],"match":row["first"]==row["second"]}
        result["reproducibility"]={"status":"pass" if all(x["match"] for m in rows.values() for x in m.values()) else "blocked","formats":rows}
    except (OSError,ValueError,KeyError,TypeError,AttributeError):result["missing"].append("reproducibility")
    for name,file in (("golden","golden-full.json"),("resilience","resilience.json")):
        try:
            d=read(work,file)
            if d["status"] not in ("pass","fail","blocked"):raise ValueError("Invalid status")
            result[name]={"status":d["status"],"receipt_sha256":hashlib.sha256((work/file).read_bytes()).hexdigest()}
        except (OSError,ValueError,KeyError,TypeError,AttributeError):result["missing"].append(name)
    if not result["missing"]:
        result["status"]="pass" if all(result[k]["status"]=="pass" for k in ("regression","coverage","performance","reproducibility","golden","resilience")) else "fail"
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--work",required=True);p.add_argument("--out",required=True);a=p.parse_args()
    try:
        result=collect(a.work)
        with Path(a.out).open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
        print("CI evidence:",result["status"],"; missing:",", ".join(result["missing"]) or "none")
        return 0 if result["status"]=="pass" else 2
    except (OSError,ValueError,KeyError,TypeError):return 2
if __name__=="__main__":raise SystemExit(main())
