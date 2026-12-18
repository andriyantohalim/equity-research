"""Stable defect categories and non-causal triage hypotheses from diagnostic evidence."""
from debug_trace import STAGES
from debug_review import REVIEW_CODES

# code: area, severity, hypothesis, regression target
CATALOG={
 "policy_check_failed":("security_policy","critical","Policy files unavailable or inconsistent","policy"),
 "installation_incomplete":("installation","high","Interpreter, package or dependency mismatch","installation"),
 "session_binding_failed":("calculation","high","Missing or altered analytical results or receipt mismatch","session_binding"),
 "report_binding_failed":("export","high","Scope, content, receipt or artifact mismatch","report_binding"),
 "binding_unavailable":("host_invocation","high","Required local execution evidence unavailable","binding"),
 "numeric_mismatch":("calculation","high","Reported value differs from canonical calculation","quality"),
 "listing_mismatch":("data_quality","high","Listing, currency or earnings basis mismatch","quality"),
 "reference_conflict":("data_quality","high","Reference observations disagree","quality"),
 "coverage_gap":("data_quality","medium","Selected coverage or evidence incomplete","quality"),
 "scope_blocked":("security_policy","critical","Selected scope or acknowledgement not permitted","quality"),
 "snapshot_invalid":("data_quality","high","Canonical snapshot failed validation","quality"),
 "source_evidence_partial":("data_quality","medium","Primary evidence or comparison incomplete","quality"),
 "visual_smoke_failed":("report_layout","high","Raster check detected a structural page problem","visual"),
 "review_unavailable":("other","medium","Quality check could not complete","quality"),
 "host_stage_failure":("host_invocation","high","Caller reports failed or blocked host stage; inspect original trace","host_trace"),
 "host_trace_unavailable":("host_invocation","medium","Host events were not exposed or supplied","host_trace"),
}
def classify(config,checks,host_stages,review_codes):
    if any(c not in REVIEW_CODES for c in review_codes):raise ValueError("Unknown review code")
    found={}
    def add(code,evidence,stage=None):
        area,severity,hypothesis,target=CATALOG[code]
        found[(code,stage)]={"code":code,"area":area,"severity":severity,"hypothesis":hypothesis,
                            "regression_target":target,"evidence":evidence,"stage":stage,"cause_status":"unconfirmed"}
    for row in checks:
        name,status=row["check"],row["status"]
        if name=="policy" and status!="pass":add("policy_check_failed","local_check")
        if name=="installation" and status!="pass":add("installation_incomplete","local_check")
        if name in ("session_binding","report_binding"):
            if status=="fail":add(name+"_failed","local_check")
            elif status!="pass":add("binding_unavailable",row["evidence"])
    for code in review_codes:add(code,"local_check")
    if not any(x["observations"] for x in host_stages.values()):add("host_trace_unavailable","unavailable")
    for stage in STAGES:
        if host_stages[stage]["status"] in ("fail","blocked"):add("host_stage_failure","caller_recorded",stage)
    return sorted(found.values(),key=lambda r:(("critical","high","medium","low").index(r["severity"]),r["code"],r["stage"] or ""))
