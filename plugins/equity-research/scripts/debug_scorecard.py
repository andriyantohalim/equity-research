"""Mechanical diagnostic score; never an investment or independent editorial score."""
WEIGHTS={"policy":15,"installation":10,"artifact_binding":25,"numerical_coverage":25,"visual":10,"independent_review":15}
UNKNOWN=("unknown","not_run","blocked")

def score(config,checks):
    by={r["check"]:r["status"] for r in checks}
    if len(by)!=len(checks):raise ValueError("Duplicate check")
    binding={"session":"session_binding","report":"report_binding"}.get(config["scope"])
    applicable=["policy","installation"]
    if binding:applicable.extend(["artifact_binding","numerical_coverage","independent_review"])
    if config["scope"]=="report" and config["format"]=="pdf":applicable.append("visual")
    states={"policy":by.get("policy","unknown"),"installation":by.get("installation","unknown"),
            "artifact_binding":by.get(binding,"unknown"),"numerical_coverage":by.get("quality","unknown"),
            "visual":by.get("visual","unknown"),"independent_review":"unknown"}
    rows=[];points=observed=total=0
    for name in WEIGHTS:
        weight=WEIGHTS[name]
        status=states[name] if name in applicable else "not_applicable"
        if status not in ("pass","fail","partial","blocked","unknown","not_run","not_applicable"):raise ValueError("Invalid check status")
        rows.append({"dimension":name,"weight":weight,"status":status})
        if status=="not_applicable":continue
        total+=weight
        if status in ("pass","fail","partial"):
            observed+=weight
            if status=="pass":points+=weight
            elif status=="partial":points+=weight/2
    return {"dimensions":rows,"observed_weight":observed,"applicable_weight":total,
            "coverage_pct":round(100*observed/total,2) if total else None,
            "observed_score_pct":round(100*points/observed,2) if observed else None,
            "status":"fail" if any(r["status"]=="fail" for r in rows) else "incomplete" if any(r["status"] in (*UNKNOWN,"partial") for r in rows) else "local_checks_pass",
            "independent_review":"not_established","scope":"Mechanical local checks only; no editorial, factual or regulatory certification."}
