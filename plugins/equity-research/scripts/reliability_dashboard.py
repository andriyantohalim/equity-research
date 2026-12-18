"""JSON dashboard for recorded evaluation results; no telemetry or live calls."""
import argparse,json
from pathlib import Path
from repeated_evaluation import compare
from evaluate import suite
from security_guard import read_json

def build(value,runs,k=3):
    result=compare(value,runs,k)
    groups={}
    for row in result["cases"]:groups.setdefault(row["skill"],[]).append(row)
    rows=[]
    for skill,cases in sorted(groups.items()):
        counts={s:sum(c["status"]==s for c in cases) for s in ("pass","fail","blocked")}
        rows.append({"skill":skill,"cases":len(cases),"counts":counts,
                     "pass_k":counts["pass"]/len(cases),"status":"fail" if counts["fail"] else "blocked" if counts["blocked"] else "pass"})
    return {"version":1,"host":runs[0]["host"],"model":runs[0]["model"],"revision":runs[0]["revision"],
            "archive_sha256":runs[0].get("archive_sha256"),"suite_hash":runs[0]["suite_hash"],"k":k,
            "pass_k":result["pass_k"],"individual_pass_rate":result["individual_pass_rate"],
            "status":result["status"],"skills":rows,"cases":result["cases"],
            "usage_status":"not_measured","scope":"Recorded reviews only; no authenticated execution or release approval."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--runs",nargs="+",required=True);p.add_argument("--k",type=int,default=3);p.add_argument("--out",required=True);a=p.parse_args()
    result=build(suite(),[read_json(x) for x in a.runs],a.k)
    with Path(a.out).open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
    return 0 if result["status"]=="pass" else 2
if __name__=="__main__":raise SystemExit(main())
