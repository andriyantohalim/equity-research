"""Explicit operation-scoped modes from observed host inventory and runtime checks."""
import argparse
import json
from host_adapter import HostAdapter
from host_capabilities import route
from runtime_qualification import qualify
from data_provider import PREFERENCES

def negotiate(capture,runtime,required,*,exports=False):
    if not isinstance(required,list) or len(set(required))!=len(required) or any(x not in PREFERENCES for x in required):
        raise ValueError("Invalid requested datasets")
    observed=capture["observations"]
    checked=HostAdapter(observed["host"],lambda:observed,lambda:capture["provider_inventory"]).capture()
    if checked!=capture:
        raise ValueError("Capture changed or inconsistent")
    routing=route(observed,runtime)
    datasets={k:checked["discovery"]["datasets"][k] for k in required}
    missing=[k for k,v in datasets.items() if not v["candidate_ids"]]
    local=routing["can_run_local_calculations"]
    export_ready=routing["can_export"]
    policy=routing["mode"]!="blocked"
    full=policy and local and (not exports or export_ready) and bool(required) and not missing
    mode=("blocked" if not policy else "full_research_candidate" if full else
          "local_analytical" if local else "limited_research" if routing["can_acquire"] else "skills_only")
    return {"mode":mode,"required_datasets":datasets,"provider_gaps":missing,
            "local_calculations":local,"export_ready":export_ready,
            "export_requested":exports,"requested_export_blocked":exports and not export_ready,
            "public_web_observed":policy and observed["capabilities"]["web_search"]["status"]=="available",
            "rating":"NO_RATING","host_acceptance":"not_established",
            "scope":"Capability candidate only; data coverage, independent review and publication gates remain separate."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--observations",required=True)
    p.add_argument("--inventory",required=True)
    p.add_argument("--dataset",action="append",default=[])
    p.add_argument("--exports",action="store_true")
    a=p.parse_args()
    try:
        from security_guard import read_json
        observed=read_json(a.observations)
        inventory=read_json(a.inventory)
        capture=HostAdapter(observed["host"],lambda:observed,lambda:inventory).capture()
        result=negotiate(capture,qualify(exports=a.exports),a.dataset,exports=a.exports)
        print(json.dumps(result,indent=2))
        return 2 if result["mode"]=="blocked" else 0
    except (ValueError,KeyError,TypeError,OSError,AttributeError):
        print(json.dumps({"mode":"blocked","rating":"NO_RATING"}))
        return 2

if __name__=="__main__":raise SystemExit(main())
