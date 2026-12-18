"""Plan provider setup using fresh observed host inventory; no connection side effects."""
import argparse,json
from data_provider import PREFERENCES,plan
from host_adapter import HostAdapter
from security_guard import read_json

def guide(observation, inventory, datasets, *, allowed_ids=None):
    if not isinstance(datasets,list) or not datasets or len(set(datasets))!=len(datasets) or any(k not in PREFERENCES for k in datasets):
        raise ValueError("Explicit supported datasets required")
    capture=HostAdapter(observation["host"],lambda:observation,lambda:inventory).capture()
    caps=observation["capabilities"]
    policy=all(caps[k]["status"]=="available" for k in ("skill_loading","policy_loading"))
    rows={}
    for key in datasets:
        ids=plan(key,inventory["inventory"],allowed_ids=allowed_ids)["candidate_ids"] if policy and inventory["discovery_status"]!="unsupported" else []
        rows[key]={"candidate_ids":ids,"action":"use_authorized_read_only_candidate" if ids else "offer_host_connection_or_supplied_evidence" if policy else "verify_plugin_activation"}
    return {"status":"candidate" if policy else "blocked","datasets":rows,
            "discovery_status":capture["provider_inventory"]["discovery_status"],
            "inventory_sha256":capture["inventory_sha256"],"authorization_granted":False,
            "executed":False,"credentials_required_in_chat":False,"host_acceptance":"not_established"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--observations",required=True);p.add_argument("--inventory",required=True)
    p.add_argument("--dataset",action="append",required=True);p.add_argument("--allow",action="append")
    a=p.parse_args()
    try:
        result=guide(read_json(a.observations),read_json(a.inventory),a.dataset,allowed_ids=a.allow)
        print(json.dumps(result));return 0 if result["status"]!="blocked" else 2
    except (ValueError,KeyError,TypeError,OSError,AttributeError):
        print(json.dumps({"status":"blocked","authorization_granted":False}));return 2
if __name__=="__main__":raise SystemExit(main())
