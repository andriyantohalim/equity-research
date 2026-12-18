"""Check independently observed private desktop setup evidence, never self-certify."""
import re
TARGETS=("windows-amd64","darwin-arm64","darwin-amd64")
HOSTS=("openai-desktop","copilot-desktop")
CHECKS=("fresh_machine_no_python","reviewed_uv_acquisition","reviewed_platform_lock","marketplace_registration","plugin_install","skill_discovery","native_mcp_before_python","decline_no_install","approved_provision","runtime_qualification","mcp_restart_discovery","hooks_disabled","hooks_enabled_or_documented_unsupported","runtime_reuse","upgrade","repair","deactivation","verified_report_delivery","native_fallback_denied")
def sha(v,n=64):return isinstance(v,str) and bool(re.fullmatch(r"[0-9a-f]{"+str(n)+"}",v))
def assess(records,revision,expected):
    """expected maps host/target to independently staged candidate receipt SHA."""
    if not sha(revision,40) or not isinstance(records,list) or len(records)>18 or not isinstance(expected,dict):raise ValueError("invalid evidence inventory")
    keys={h+"/"+t for h in HOSTS for t in TARGETS}
    if set(expected)!=keys or not all(sha(v) for v in expected.values()):raise ValueError("exact candidate receipt inventory required")
    groups={key:[] for key in keys};ids=set();traces=set()
    for row in records:
        key=row["host"]+"/"+row["target"]
        if key not in groups or row["revision"]!=revision or row["candidate_receipt_sha256"]!=expected[key]:raise ValueError("candidate identity mismatch")
        for field in ("run_id","app_version","reviewer"):
            if not isinstance(row[field],str) or not row[field].strip() or len(row[field])>256:raise ValueError("observation metadata required")
        if not all(sha(row[k]) for k in ("trace_sha256","artifact_sha256","runtime_receipt_sha256")) or row["run_id"] in ids or row["trace_sha256"] in traces:raise ValueError("missing or repeated trace")
        ids.add(row["run_id"]);traces.add(row["trace_sha256"])
        checks=row["checks"]
        if set(checks)!=set(CHECKS) or any(v not in ("pass","fail","blocked") for v in checks.values()):raise ValueError("exact checks required")
        groups[key].append(row)
    result={key:{"runs":len(rows),"status":"recorded_candidate" if len(rows)==3 and len({r["app_version"] for r in rows})==1 and all(all(v=="pass" for v in r["checks"].values()) for r in rows) else "blocked"} for key,rows in sorted(groups.items())}
    return {"status":"recorded_candidate" if all(v["status"]=="recorded_candidate" for v in result.values()) else "blocked","targets":result,"host_acceptance":"not_established","scope":"Review original traces, actual host availability and downloaded artifacts independently. Synthetic records cannot certify acceptance."}
