"""Conservative capability routing from observed host probes, not host identification."""
import argparse
import json

HOSTS=("chatgpt","codex","copilot","other")
CAPABILITIES=("skill_loading","policy_loading","python_execution","web_search",
              "authorized_data_provider","artifact_export","independent_review","delegation")
STATES=("available","unavailable","unknown")

def template(host):
    if host not in HOSTS:raise ValueError("Unsupported declared host")
    return {"host":host,"capabilities":{k:{"status":"unknown","evidence":""} for k in CAPABILITIES}}

def route(record,runtime):
    if record.get("host") not in HOSTS or set(record.get("capabilities",{}))!=set(CAPABILITIES):
        raise ValueError("Exact capability inventory required")
    observed=set()
    for k,row in record["capabilities"].items():
        if not isinstance(row,dict) or row.get("status") not in STATES:
            raise ValueError("Invalid capability state")
        if row["status"]!="unknown" and (not isinstance(row.get("evidence"),str) or not row["evidence"].strip()):
            raise ValueError("Observed capability requires evidence")
        if row["status"]=="available":observed.add(k)
    if runtime.get("profile") not in ("full","dev","skills_only"):
        raise ValueError("Invalid local runtime probe")
    policy={"skill_loading","policy_loading"}<=observed
    python_observed="python_execution" in observed
    python=policy and python_observed and runtime["profile"] in ("full","dev") and runtime.get("core_qualified") is True
    acquisition=policy and bool(observed & {"web_search","authorized_data_provider"})
    return {"host_declared":record["host"],"mode":"blocked" if not policy else
            "full_runtime_candidate" if python and acquisition else "local_analytical_candidate" if python else "limited_research",
            "python_execution_observed":python_observed,
            "fundamentals_smoke":runtime.get("execution",{}).get("fundamentals","not_checked"),
            "can_run_local_calculations":python,"can_acquire":acquisition,
            "can_export":python and "artifact_export" in observed and runtime.get("export_qualified") is True,
            "can_delegate":policy and "delegation" in observed,
            "independent_review_available":policy and "independent_review" in observed,
            "rating":"NO_RATING","host_acceptance":"not_established",
            "limitations":"Recorded host observations and local synthetic execution probes only. No permission grant, live host test or source certification."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--host",choices=HOSTS)
    p.add_argument("--observations")
    p.add_argument("--probe-exports",action="store_true")
    a=p.parse_args()
    if bool(a.host)==bool(a.observations):p.error("Choose one input")
    try:
        if a.host:result=template(a.host)
        else:
            from runtime_qualification import qualify
            from security_guard import read_json
            result=route(read_json(a.observations),qualify(exports=a.probe_exports))
        print(json.dumps(result,indent=2))
        return 2 if result.get("mode")=="blocked" else 0
    except (ValueError,KeyError,TypeError,OSError):return 2

if __name__=="__main__":raise SystemExit(main())
