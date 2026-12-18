"""Rank measured uncovered trust paths and compute remaining production coverage gaps."""
import argparse
import hashlib
import json
import math
from pathlib import Path
from coverage_gate import assess,CRITICAL,RELEASE_TARGETS

def summarize(data):
    result=assess(data)
    branches=data.get("meta",{}).get("branch_coverage") is True
    totals={"overall":[0,0],"critical":[0,0],"critical_branches":[0,0]}
    rows=[]
    for path,row in data["files"].items():
        name=path.replace("\\","/").rsplit("/",1)[-1]
        if not name.endswith(".py"):continue
        s=row["summary"];covered,total=s["covered_lines"],s["num_statements"]
        totals["overall"][0]+=covered;totals["overall"][1]+=total
        critical=name in CRITICAL
        cb,tb=(s["covered_branches"],s["num_branches"]) if branches else (0,0)
        if critical:
            totals["critical"][0]+=covered;totals["critical"][1]+=total
            totals["critical_branches"][0]+=cb;totals["critical_branches"][1]+=tb
        if total>covered or (branches and tb>cb):
            rows.append({"module":name,"critical":critical,"uncovered_statements":total-covered,
                         "uncovered_branches":tb-cb if branches else None,
                         "missing_lines":row.get("missing_lines",[]),"missing_branches":row.get("missing_branches",[]) if branches else None})
    targets={**RELEASE_TARGETS,"critical_branches":90.0}
    gaps={}
    for key,(covered,total) in totals.items():
        gaps[key]={"target_percent":targets[key],"covered":covered,"total":total,
                   "additional_required":max(0,math.ceil(total*targets[key]/100)-covered) if total else None}
    rows.sort(key=lambda r:(not r["critical"],-(r["uncovered_statements"]+(r["uncovered_branches"] or 0)),r["module"]))
    return {"status":result["release_status"],"gaps":gaps,"priority":rows,
            "scope":"Measured line/branch deficits at this revision and denominator; targets are not claims of semantic or host qualification."}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--coverage",required=True);p.add_argument("--out",required=True);p.add_argument("--require-targets",action="store_true");a=p.parse_args()
    try:
        raw=Path(a.coverage).read_bytes();result=summarize(json.loads(raw));result["coverage_sha256"]=hashlib.sha256(raw).hexdigest()
        with Path(a.out).open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
        print(json.dumps({"status":result["status"],"gaps":result["gaps"]},indent=2))
        return 2 if a.require_targets and result["status"]!="targets_met" else 0
    except (OSError,ValueError,KeyError,TypeError):return 2
if __name__=="__main__":raise SystemExit(main())
