"""Local private-beta issue ledger; no telemetry, submission or independent certification."""
import argparse
import json
import re
from pathlib import Path

AREAS=("installation","host_invocation","data_quality","calculation","report_layout",
       "export","security_policy","performance","documentation","other")
SEVERITIES=("critical","high","medium","low")
STATES=("open","investigating","fix_pending","resolved")
HOSTS=("chatgpt","codex","copilot","other")
SHA=re.compile(r"[0-9a-f]{64}")
REV=re.compile(r"[0-9a-f]{40}")
ID=re.compile(r"BETA-[0-9]{1,8}")

def template(revision,archive_sha256):
    if not isinstance(revision,str) or not REV.fullmatch(revision) or not isinstance(archive_sha256,str) or not SHA.fullmatch(archive_sha256):
        raise ValueError("Exact revision and archive digest required")
    return {"version":1,"revision":revision,"archive_sha256":archive_sha256,"issues":[]}

def summarize(record):
    expected=template(record["revision"],record["archive_sha256"])
    if set(record)!=set(expected) or type(record["version"]) is not int or record["version"]!=1:
        raise ValueError("Invalid beta ledger")
    issues=record["issues"]
    if not isinstance(issues,list) or len(issues)>10000:raise ValueError("Invalid issue list")
    seen=set();counts={k:0 for k in SEVERITIES};unresolved=[];resolved=0
    for row in issues:
        fields={"id","host","area","severity","state","issue_number","retest_sha256"}
        if not isinstance(row,dict) or set(row)!=fields:
            raise ValueError("Use structured fields only; no raw logs or personal information")
        ident=row["id"];number=row["issue_number"];retest=row["retest_sha256"]
        if not isinstance(ident,str) or not ID.fullmatch(ident) or ident in seen:
            raise ValueError("Invalid or duplicate issue ID")
        seen.add(ident)
        if row["host"] not in HOSTS or row["area"] not in AREAS or row["severity"] not in SEVERITIES or row["state"] not in STATES:
            raise ValueError("Invalid issue classification")
        if number is not None and (type(number) is not int or number<=0):
            raise ValueError("Invalid optional issue number")
        if retest is not None and (not isinstance(retest,str) or not SHA.fullmatch(retest)):
            raise ValueError("Invalid retest digest")
        if row["state"]=="resolved":
            if retest is None:raise ValueError("Resolved issue requires retest evidence digest")
            resolved+=1
        else:
            counts[row["severity"]]+=1
            unresolved.append(ident)
    return {"version":1,"revision":record["revision"],"archive_sha256":record["archive_sha256"],
            "status":"blocked" if counts["critical"] or counts["high"] else "review_required",
            "total_issues":len(issues),"resolved":resolved,"unresolved_by_severity":counts,
            "unresolved_ids":unresolved,"external_beta":"not_established",
            "scope":"Recorded issue status only; reviewer must verify retest evidence and actual participant results. No automatic submission or release approval."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    t=sub.add_parser("prepare")
    t.add_argument("--revision",required=True);t.add_argument("--archive-sha256",required=True);t.add_argument("--out",required=True)
    s=sub.add_parser("summary");s.add_argument("--ledger",required=True)
    a=p.parse_args()
    try:
        if a.command=="prepare":
            result=template(a.revision,a.archive_sha256)
            with Path(a.out).open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
        else:result=summarize(json.loads(Path(a.ledger).read_text(encoding="utf-8")))
        print(json.dumps(result,indent=2))
        return 2 if result.get("status")=="blocked" else 0
    except (ValueError,KeyError,TypeError,OSError):return 2
if __name__=="__main__":raise SystemExit(main())
