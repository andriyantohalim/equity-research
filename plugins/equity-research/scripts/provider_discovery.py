"""Assess capabilities from a trusted host inventory, not from tool names or web content."""
from data_provider import plan, PREFERENCES
import argparse
import json
from pathlib import Path

def discover(datasets, inventory, *, discovery_status, allowed_ids=None):
    if discovery_status not in ("complete","partial","unsupported"):
        raise ValueError("Unknown discovery status")
    if not isinstance(datasets,list) or not datasets or len(set(datasets))!=len(datasets):
        raise ValueError("Unique requested dataset list required")
    if not isinstance(inventory,list) or discovery_status=="unsupported" and inventory:
        raise ValueError("Invalid inventory for discovery scope")
    rows={}
    for dataset in datasets:
        candidates=plan(dataset,inventory,allowed_ids=allowed_ids)["candidate_ids"]
        connected=[entry for entry in inventory if dataset in entry["datasets"]]
        if candidates:
            status="available"
        elif discovery_status=="unsupported":
            status="discovery_unsupported"
        elif connected:
            status="no_eligible_provider"
        elif discovery_status=="complete":
            status="not_visible"
        else:
            status="unknown"
        rows[dataset]={"status":status,"candidate_ids":candidates,
                       "notify":not bool(candidates)}
    return {"version":1,"discovery_status":discovery_status,"datasets":rows,
            "scope":"Trusted host inventory assessment only; no provider called or authorization granted."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inventory",required=True,type=Path)
    p.add_argument("--dataset",action="append",required=True,choices=tuple(PREFERENCES))
    p.add_argument("--discovery-status",required=True,choices=("complete","partial","unsupported"))
    a=p.parse_args()
    print(json.dumps(discover(a.dataset,json.loads(a.inventory.read_text()),discovery_status=a.discovery_status),indent=2))

if __name__=="__main__":main()
