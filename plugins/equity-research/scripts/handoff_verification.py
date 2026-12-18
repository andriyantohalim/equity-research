"""Bind observed workflow events to exact stage outputs and dependency digests."""
from invocation_trace import check as trace_check
from workflow import stages_for
from skill_output import check as output_check
from guardrail_engine import digest

def check(snapshot,trace,outputs):
    prior=trace_check(snapshot,trace)
    issues=list(prior["issues"]);graph=stages_for(snapshot);seen={}
    if not isinstance(outputs,dict):raise ValueError("Stage outputs required")
    for event in trace["events"]:
        stage=event["stage"]
        if stage=="preflight":continue
        if stage in seen:issues.append("Duplicate stage: "+stage);continue
        row=outputs.get(stage)
        if row is None:issues.append("Missing output: "+stage);continue
        if row.get("skill")!=event["skill"] or row.get("status")!="complete_candidate":issues.append("Unqualified output: "+stage);continue
        output_check(snapshot,row)
        expected={k:seen[k] for k in graph[stage] if k in seen}
        if set(expected)!=set(graph[stage]) or event.get("inputs")!=expected or event.get("output_sha256")!=digest(row):
            issues.append("Handoff mismatch: "+stage);continue
        seen[stage]=digest(row)
    if set(outputs)!=set(seen):issues.append("Output inventory mismatch")
    if set(graph)-set(seen)-{"macro"}:issues.append("Required handoffs missing")
    return {"status":"blocked" if issues else "recorded_handoffs_pass","issues":issues,"stages":sorted(seen),
            "scope":"Recorded outputs and dependency hashes only; not authenticated execution or independent semantic review."}
