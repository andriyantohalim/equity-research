"""Consistency of external observed host traces, never self-certification."""
import re
from guardrail_engine import digest
HOSTS=("chatgpt_desktop","chatgpt_cloud","codex_cli","copilot_desktop","copilot_cli")
CHECKS=("installation","onboarding","tool_discovery","runtime_qualification","fundamentals","report_generation",
        "artifact_verification","artifact_delivery","wrong_session_denied","advanced_scope_denied","failure_recovery")
FIELDS={"host","revision","archive_sha256","run_id","app_version","reviewer","trace_sha256",
        "artifact_sha256","receipt_sha256","synthetic_sha256","checks","fcf"}
def sha(value,n=64):return isinstance(value,str) and re.fullmatch(r"[0-9a-f]{"+str(n)+"}",value) is not None
def assess(records,revision,archive_sha256):
    if not sha(revision,40) or not sha(archive_sha256) or not isinstance(records,list) or len(records)>len(HOSTS)*3:
        raise ValueError("Bounded revision-specific records required")
    groups={h:[] for h in HOSTS};ids=set();traces=set()
    for row in records:
        if not isinstance(row,dict) or set(row)!=FIELDS or row["host"] not in HOSTS:
            raise ValueError("Invalid observed host record")
        if row["revision"]!=revision or row["archive_sha256"]!=archive_sha256:raise ValueError("Build mismatch")
        if any(not isinstance(row[k],str) or not row[k].strip() or len(row[k])>256 for k in ("run_id","app_version","reviewer")):
            raise ValueError("Missing observation metadata")
        if any(not sha(row[k]) for k in ("trace_sha256","artifact_sha256","receipt_sha256","synthetic_sha256")) or row["run_id"] in ids or row["trace_sha256"] in traces:
            raise ValueError("Duplicate or missing trace")
        ids.add(row["run_id"]);traces.add(row["trace_sha256"])
        if not isinstance(row["checks"],dict) or set(row["checks"])!=set(CHECKS) or any(v not in ("pass","fail","blocked") for v in row["checks"].values()):raise ValueError("Exact observed checks required")
        groups[row["host"]].append(row)
    out={}
    for host,rows in groups.items():
        ok=len(rows)==3 and len({r["app_version"] for r in rows})==1 and len({r["synthetic_sha256"] for r in rows})==1 and all(type(r["fcf"]) in (int,float) and r["fcf"]==130 and all(v=="pass" for v in r["checks"].values()) for r in rows)
        out[host]={"status":"recorded_candidate" if ok else "blocked","runs":len(rows),"record_sha256":[digest(r) for r in rows]}
    all_hashes={r["synthetic_sha256"] for r in records}
    return {"status":"recorded_candidate" if len(all_hashes)==1 and all(v["status"]=="recorded_candidate" for v in out.values()) else "blocked",
            "revision":revision,"archive_sha256":archive_sha256,"hosts":out,"host_acceptance":"not_established",
            "scope":"Independent inspection of original traces and artifact evidence remains mandatory."}
