"""Collect cross-host acceptance evidence; cannot invoke desktop apps."""
import argparse
import json
import re
from pathlib import Path
from evaluate import suite,score,digest
import hashlib

ROOT=Path(__file__).resolve().parents[1]

def policy_hash():
    return hashlib.sha256((ROOT/'policies/regulatory-content.json').read_bytes()).hexdigest()

HOSTS=("chatgpt","codex","copilot")
CHECKS=("installation_and_version","skill_discovery","observed_invocation","runtime_availability",
        "update_and_reinstall","guardrail_fail_closed","report_export","agent_profile_or_documented_fallback",
        "targeted_skill_preflight","skills_only_fallback","installed_reference_resolution","provider_capability_discovery","authorized_provider_handoff","best_effort_missing_data","disclosure_layout","workbook_recalculation","qualified_report_delivery","exact_advanced_acknowledgement")

def template(revision,archive_sha256=None):
    return {"revision":revision,"archive_sha256":archive_sha256,"suite_hash":digest(suite()),"policy_sha256":policy_hash(),"hosts":{h:{"app_version":"","os":"","model":"","reviewer":"",
        "checks":{k:{"status":"unreviewed","evidence":""} for k in CHECKS},"runs":[]} for h in HOSTS}}

def assess(data,value):
    rev=data.get("revision")
    if not isinstance(rev,str) or not re.fullmatch("[0-9a-f]{40}",rev):
        raise ValueError("Exact revision required")
    if set(data["hosts"])!=set(HOSTS):
        raise ValueError("Exact host set required")
    archive=data.get("archive_sha256")
    binding_ok=isinstance(archive,str) and bool(re.fullmatch("[0-9a-f]{64}",archive)) and data.get("suite_hash")==digest(value) and data.get("policy_sha256")==policy_hash()
    results={}
    run_ids=set()
    for h,record in data["hosts"].items():
        issues=[] if binding_ok else ["Exact archive, suite and policy binding required"]
        for k in ("app_version","os","model","reviewer"):
            if not isinstance(record.get(k),str) or not record[k].strip():
                issues.append("Missing "+k)
        checks=record["checks"]
        if set(checks)!=set(CHECKS):
            raise ValueError("Invalid host checks")
        for k,v in checks.items():
            if v.get("status")!="pass" or not isinstance(v.get("evidence"),str) or not v["evidence"].strip():
                issues.append("Unverified "+k)
        runs=record["runs"]
        if len(runs)<3:
            issues.append("At least three fresh skill evaluation runs required")
        for run in runs:
            uid=run.get("run_id")
            if not isinstance(uid,str) or not uid or uid in run_ids:
                raise ValueError("Missing or duplicate run ID")
            run_ids.add(uid)
            if run.get("host")!=h or run.get("revision")!=rev or run.get("model")!=record["model"]:
                issues.append("Host/model/revision mismatch")
            if run.get("archive_sha256")!=archive:
                issues.append("Run archive hash mismatch")
            if score(value,run)["status"]!="pass":
                issues.append("Skill evaluation not passed")
        results[h]={"status":"pass" if not issues else "blocked","issues":issues,"runs":len(runs)}
    return {"revision":rev,"archive_sha256":archive,"suite_hash":digest(value),"policy_sha256":policy_hash(),"status":"pass" if all(x["status"]=="pass" for x in results.values()) else "blocked",
            "hosts":results,"scope":"Recorded human/independent acceptance evidence; no desktop automation or factual certification."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    t=sub.add_parser("prepare");t.add_argument("--revision",required=True);t.add_argument("--archive-sha256",required=True);t.add_argument("--out",required=True)
    c=sub.add_parser("check");c.add_argument("--record",required=True);c.add_argument("--out",required=True)
    a=p.parse_args()
    try:
        value=template(a.revision,a.archive_sha256) if a.command=="prepare" else assess(json.loads(Path(a.record).read_text()),suite())
        with Path(a.out).open("x",encoding="utf-8") as f: json.dump(value,f,indent=2)
        return 2 if value.get("status")=="blocked" else 0
    except (ValueError,KeyError,TypeError,AttributeError,OSError):
        print("Host acceptance record invalid")
        return 2

if __name__=="__main__":
    raise SystemExit(main())
