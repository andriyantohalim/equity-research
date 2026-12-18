"""First-run guidance. No persisted profile, telemetry, installation or data access."""
import argparse
import json
from host_capabilities import HOSTS,template,route

GOALS={
    "lookup":"Resolve the issuer, listing and currency for NVDA. Cite dated sources.",
    "fundamentals":"Summarize NVDA revenue, profitability and cash flow using verified filings. Explain missing data.",
    "technical":"Describe NVDA historical price and volume using verified OHLCV. No trading signals.",
    "full":"Prepare comprehensive evidence-based NVDA research. Explain missing evidence and distinguish facts from assumptions.",
    "demo":"Run the explicitly synthetic local report tutorial. Do not treat the fixture as live research.",
}
def guide(host,goal,observations=None,runtime=None):
    if host not in HOSTS or goal not in GOALS:raise ValueError("Unknown host or research goal")
    if observations is not None and observations.get("host")!=host:
        raise ValueError("Observation host mismatch")
    decision=route(template(host) if observations is None else observations,
                   {"profile":"skills_only"} if runtime is None else runtime)
    steps=[
        {"id":"install","action":"Select the installed Equity Research plugin in a fresh supported host session."},
        {"id":"smoke","action":"Invoke equity-research-smoke-test and observe actual skill invocation; marker text alone is insufficient."},
        {"id":"capabilities","action":"Check policy access, runtime and permitted source capabilities; never infer access from host name."},
    ]
    if decision["mode"]=="blocked":
        next_action="verify_installation_and_policy"
    elif goal=="demo" and not decision["can_run_local_calculations"]:
        next_action="use_approved_local_runtime"
    elif goal!="demo" and not decision["can_acquire"]:
        next_action="supply_authorized_evidence_or_narrow_scope"
    elif goal in ("technical","full") and not decision["can_run_local_calculations"]:
        next_action="offer_factual_brief_without_unverified_calculations"
    else:
        next_action="start_selected_research"
    return {"version":1,"host":host,"goal":goal,"steps":steps,"next_action":next_action,
            "example_prompt":GOALS[goal],"route":decision,
            "research_profile":"standard_research","advanced_acknowledgement":"separate_current_request_if_applicable",
            "rating":"NO_RATING","privacy":"No names, holdings, credentials or persistent user profile required.",
            "scope":"Guidance only; does not install, invoke skills, verify sources or generate reports."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--host",choices=HOSTS,required=True)
    p.add_argument("--goal",choices=GOALS,default="lookup")
    p.add_argument("--observations")
    a=p.parse_args()
    try:
        if a.observations:
            from security_guard import read_json
            from runtime_qualification import qualify
            result=guide(a.host,a.goal,read_json(a.observations),qualify())
        else:result=guide(a.host,a.goal)
        print(json.dumps(result,indent=2))
        return 0
    except (ValueError,KeyError,TypeError,OSError,AttributeError):return 2
if __name__=="__main__":raise SystemExit(main())
