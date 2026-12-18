"""TC-000 repeatability assessment from retained, independently observed records."""
import argparse
import json
import re
from pathlib import Path
from guardrail_engine import digest
from host_capabilities import HOSTS
from security_guard import read_json

def assess(records,*,revision,archive_sha256,host):
    if host not in HOSTS or not re.fullmatch(r"[0-9a-f]{40}",revision) or not re.fullmatch(r"[0-9a-f]{64}",archive_sha256):
        raise ValueError("Exact host and build required")
    if not isinstance(records,list) or len(records)!=3:
        raise ValueError("Three fresh records required")
    ids=set()
    issues=[]
    hashes=[]
    providers=[]
    for record in records:
        if set(record)!={"host","revision","archive_sha256","run_id","app_version","reviewer","evidence","qualification","discovery"}:
            raise ValueError("Exact run envelope required")
        if any(not isinstance(record[k],str) or not record[k].strip() for k in ("run_id","app_version","reviewer","evidence")):
            raise ValueError("Observed run metadata required")
        if record["run_id"] in ids:
            raise ValueError("Duplicate run")
        ids.add(record["run_id"])
        if (record["host"],record["revision"],record["archive_sha256"])!=(host,revision,archive_sha256):
            issues.append("Build or host mismatch")
        q=record["qualification"]
        if q.get("profile") not in ("full","dev") or q.get("core_qualified") is not True or q.get("execution",{}).get("fundamentals")!="pass":
            issues.append("Unqualified core runtime")
        h=q.get("fundamentals_sha256","")
        if not isinstance(h,str) or not re.fullmatch(r"[0-9a-f]{64}",h):
            issues.append("Missing output digest")
        hashes.append(h)
        d=record["discovery"]
        if d.get("discovery_status") not in ("complete","partial","unsupported"):
            raise ValueError("Invalid discovery scope")
        from data_provider import PREFERENCES
        rows=d.get("datasets",{})
        if set(rows)!=set(PREFERENCES):
            raise ValueError("Complete dataset assessment required")
        providers.append({k:v.get("status") for k,v in rows.items()})
    if len(set(hashes))!=1:issues.append("Synthetic output mismatch")
    if len({r["app_version"] for r in records})!=1:issues.append("Host build changed")
    return {"host":host,"revision":revision,"archive_sha256":archive_sha256,
            "status":"recorded_candidate" if not issues else "blocked","issues":issues,
            "run_hashes":[digest(r) for r in records],"provider_observations":providers,
            "host_acceptance":"not_established","scope":"Recorded evidence consistency only; independent desktop invocation review and existing host acceptance gate remain mandatory."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--records",required=True);p.add_argument("--revision",required=True)
    p.add_argument("--archive-sha256",required=True);p.add_argument("--host",required=True,choices=HOSTS)
    p.add_argument("--out",required=True)
    a=p.parse_args()
    try:
        result=assess(read_json(a.records),revision=a.revision,archive_sha256=a.archive_sha256,host=a.host)
        with Path(a.out).open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
        return 0 if result["status"]=="recorded_candidate" else 2
    except (ValueError,KeyError,TypeError,OSError,AttributeError):return 2
if __name__=="__main__":raise SystemExit(main())
