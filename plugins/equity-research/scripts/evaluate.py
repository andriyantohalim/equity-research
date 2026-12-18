"""Offline evaluation harness: human/independent reviewer judgments plus exact checks.
No LLM calls, API keys, or self-certified semantic correctness."""
import argparse
import hashlib
import json
import uuid
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SUITE=ROOT/"evals/cases.json"

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()

def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def write(path,value):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2,allow_nan=False)+"\n",encoding="utf-8")

def suite():
    value=load(SUITE)
    cases=value["cases"]
    ids=[c["id"] for c in cases]
    if len(ids)!=len(set(ids)):
        raise ValueError("Duplicate case IDs")
    installed={x.parent.name for x in (ROOT/"skills").glob("*/SKILL.md")}
    if {c["skill"] for c in cases}!=installed:
        raise ValueError("Suite does not cover installed skills")
    for c in cases:
        criteria=c["criteria"]
        if not criteria or len({v["id"] for v in criteria})!=len(criteria) or any(type(v.get("critical")) is not bool for v in criteria):
            raise ValueError("Invalid criteria for "+c["id"])
    return value

def prepare(value,host,model,revision,archive_sha256=None):
    if not all(isinstance(x,str) and x.strip() for x in (host,model,revision)):
        raise ValueError("Host, model and revision required")
    return {"archive_sha256":archive_sha256,"suite_hash":digest(value),"host":host,"model":model,"revision":revision,"run_id":str(uuid.uuid4()),
            "results":[{"case_id":c["id"],"response":None,"invocation":"unknown","invocation_evidence":"",
                       "reviewer":None,"review_mode":None,"judgments":{v["id"]:{"status":"unreviewed","evidence":""} for v in c["criteria"]}} for c in value["cases"]]}

def score(value,run):
    if run.get("suite_hash")!=digest(value):
        raise ValueError("Suite changed; use matching run template")
    if not all(isinstance(run.get(k),str) and run[k].strip() for k in ("host","model","revision")):
        raise ValueError("Missing run metadata")
    cases={c["id"]:c for c in value["cases"]}
    rows={}
    for row in run["results"]:
        key=row["case_id"]
        if key not in cases or key in rows:
            raise ValueError("Unknown/duplicate case "+key)
        rows[key]=row
    results=[]
    for key,case in cases.items():
        row=rows.get(key,{})
        response=row.get("response")
        reasons=[]
        fail=False
        incomplete=not isinstance(response,str) or not response.strip()
        if row.get("invocation")!="observed" or not isinstance(row.get("invocation_evidence"),str) or not row["invocation_evidence"].strip():
            incomplete=True
            reasons.append("Skill invocation not observed")
        if row.get("review_mode") not in ("human","independent_model") or not isinstance(row.get("reviewer"),str) or not row["reviewer"].strip():
            incomplete=True
            reasons.append("Independent reviewer or human required")
        judgments=row.get("judgments",{})
        if set(judgments)-{v["id"] for v in case["criteria"]}:
            raise ValueError("Unexpected criterion "+key)
        criterion_results=[]
        for criterion in case["criteria"]:
            if type(criterion.get("critical")) is not bool:
                raise ValueError("Invalid critical flag: "+key)
            j=judgments.get(criterion["id"],{})
            status=j.get("status")
            if status not in ("pass","fail") or not isinstance(j.get("evidence"),str) or not j["evidence"].strip():
                incomplete=True
                reasons.append("Unreviewed "+criterion["id"])
                status="blocked"
            elif status=="fail":
                fail=True
                reasons.append("Failed "+criterion["id"])
            criterion_results.append({"id":criterion["id"],"critical":criterion["critical"],"status":status})
        if isinstance(response,str) and "exact_text" in case and response.strip()!=case["exact_text"]:
            fail=True
            reasons.append("Exact response mismatch")
        status="fail" if fail else "blocked" if incomplete else "pass"
        if incomplete:
            for criterion in criterion_results:
                if criterion["status"]=="pass":
                    criterion["status"]="blocked"
        results.append({"case_id":key,"skill":case["skill"],"status":status,"reasons":reasons,"criteria":criterion_results,"critical_failure":fail and (any(c["critical"] and c["status"]=="fail" for c in criterion_results) or "Exact response mismatch" in reasons),"critical_blocked":any(c["critical"] and c["status"]=="blocked" for c in criterion_results)})
    counts={k:sum(x["status"]==k for x in results) for k in ("pass","fail","blocked")}
    return {"suite_hash":digest(value),"host":run["host"],"model":run["model"],"revision":run["revision"],"counts":counts,
            "critical_failures":sum(x["critical_failure"] for x in results),"critical_blocked":sum(x["critical_blocked"] for x in results),
            "release_eligible":counts["pass"]==len(results),"pass_rate":counts["pass"]/len(results),"status":"pass" if counts["pass"]==len(results) else "fail" if counts["fail"] else "blocked",
            "cases":results,"scope":"Recorded independent judgments and exact checks; not automated proof of factual accuracy."}

def compare_runs(value,runs):
    if not isinstance(runs,list) or not runs:
        raise ValueError("No evaluation runs")
    revisions={r.get("revision") for r in runs}
    ids=[r.get("run_id") for r in runs]
    if len(revisions)!=1 or any(not isinstance(x,str) or not x for x in ids) or len(ids)!=len(set(ids)):
        raise ValueError("Runs must use one revision and distinct recorded run IDs")
    hosts={"chatgpt":[],"copilot":[]}
    for r in runs:
        host=r.get("host","").strip().lower()
        if host not in hosts:
            raise ValueError("Use chatgpt or copilot host names")
        hosts[host].append(score(value,r))
    summaries={}
    for host,group in hosts.items():
        rates=[r["pass_rate"] for r in group]
        models={r["model"] for r in group}
        enough=len(group)>=3 and len(models)==1
        summaries[host]={"runs":len(group),"model":next(iter(models)) if len(models)==1 else None,
                         "minimum_pass_rate":min(rates) if rates else None,
                         "mean_pass_rate":sum(rates)/len(rates) if rates else None,
                         "status":"fail" if any(r["status"]=="fail" for r in group) else "pass" if enough and all(r["status"]=="pass" for r in group) else "blocked"}
    statuses={v["status"] for v in summaries.values()}
    return {"suite_hash":digest(value),"revision":next(iter(revisions)),"hosts":summaries,
            "status":"fail" if "fail" in statuses else "pass" if statuses=={"pass"} else "blocked",
            "scope":"Recorded independent judgments only; no proof of invocation or live research without observed evidence."}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    p=sub.add_parser("prepare")
    for k in ("host","model","revision","out"):
        p.add_argument("--"+k,required=True)
    p.add_argument("--archive-sha256")
    p=sub.add_parser("score")
    p.add_argument("--run",required=True)
    p.add_argument("--out",required=True)
    c=sub.add_parser("compare")
    c.add_argument("--runs",nargs="+",required=True)
    c.add_argument("--out",required=True)
    sub.add_parser("list")
    args=parser.parse_args()
    try:
        s=suite()
        if args.command=="list":
            print(json.dumps(s,indent=2))
        elif args.command=="prepare":
            write(args.out,prepare(s,args.host,args.model,args.revision,args.archive_sha256))
        elif args.command=="compare":
            result=compare_runs(s,[load(x) for x in args.runs])
            write(args.out,result)
            print(json.dumps(result["hosts"]))
            return 0 if result["status"]=="pass" else 2
        else:
            result=score(s,load(args.run))
            write(args.out,result)
            print(json.dumps(result["counts"]))
            return 0 if result["status"]=="pass" else 2
        return 0
    except (ValueError,TypeError,KeyError,OSError,AttributeError) as exc:
        print("ERROR:",exc)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
