"""Opt-in adapter runner; external commands must be trusted and explicitly configured."""
import argparse,json,subprocess,tempfile,uuid
from pathlib import Path
from evaluate import suite,score
from security_guard import read_json

def compare(value,runs,k=3):
    if type(k) is not int or k<3 or len(runs)!=k:raise ValueError("Exact repeat count required")
    binding=("host","model","revision","archive_sha256","suite_hash")
    if any(any(r.get(x)!=runs[0].get(x) for x in binding) for r in runs):raise ValueError("Run binding mismatch")
    ids=[r.get("run_id") for r in runs]
    if any(not isinstance(i,str) or not i for i in ids) or len(set(ids))!=k:raise ValueError("Distinct run IDs required")
    graded=[score(value,r) for r in runs]
    rows=[]
    for i,c in enumerate(value["cases"]):
        states=[g["cases"][i]["status"] for g in graded]
        rows.append({"case_id":c["id"],"skill":c["skill"],"states":states,
                     "status":"fail" if "fail" in states else "pass" if all(s=="pass" for s in states) else "blocked"})
    return {"k":k,"cases":rows,"pass_k":sum(r["status"]=="pass" for r in rows)/len(rows),
            "individual_pass_rate":sum(g["counts"]["pass"] for g in graded)/(len(rows)*k),
            "status":"fail" if any(r["status"]=="fail" for r in rows) else "pass" if all(r["status"]=="pass" for r in rows) else "blocked",
            "scope":"Recorded independent judgments; structured output comparison separate. No proof of host authenticity."}

def execute(case,command,*,timeout=180):
    if not isinstance(command,list) or not command or not Path(command[0]).is_absolute() or not all(isinstance(x,str) and x for x in command):
        raise ValueError("Explicit trusted absolute executable and argv required")
    run_id=str(uuid.uuid4())
    with tempfile.TemporaryDirectory(prefix="equity-eval-") as tmp:
        try:
            result=subprocess.run(command,input=json.dumps({"run_id":run_id,"case":case}),text=True,capture_output=True,cwd=tmp,timeout=timeout,check=False)
            if result.returncode or len(result.stdout)>2_000_000:return {"run_id":run_id,"status":"adapter_failed"}
            output=json.loads(result.stdout)
            if not isinstance(output,dict):raise ValueError("Invalid adapter response")
            return {"run_id":run_id,"status":"awaiting_independent_review","output":output}
        except (subprocess.TimeoutExpired,OSError,ValueError):return {"run_id":run_id,"status":"adapter_failed"}

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="mode",required=True)
    c=sub.add_parser("compare");c.add_argument("--runs",nargs="+",required=True);c.add_argument("--k",type=int,default=3)
    e=sub.add_parser("execute");e.add_argument("--case",required=True);e.add_argument("--command-json",required=True);e.add_argument("--out",required=True);e.add_argument("--k",type=int,default=3)
    a=p.parse_args();v=suite()
    if a.mode=="compare":
        result=compare(v,[read_json(x) for x in a.runs],a.k);print(json.dumps(result,indent=2));return 0 if result["status"]=="pass" else 2
    if not 3<=a.k<=30:raise ValueError("Repeat count 3 to 30")
    case=next(c for c in v["cases"] if c["id"]==a.case)
    command=read_json(a.command_json)
    with Path(a.out).open("x",encoding="utf-8") as f:
        json.dump({"case_id":a.case,"runs":[execute(case,command) for _ in range(a.k)],"status":"review_required"},f,indent=2)
    return 2
if __name__=="__main__":raise SystemExit(main())
