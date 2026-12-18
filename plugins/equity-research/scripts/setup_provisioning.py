"""Explicit setup action; never install from a saved preference or host claim."""
import argparse
import json
from pathlib import Path
from setup_runtime import select_mode
from setup_diagnostics import diagnose
from setup_readiness import readiness
from setup_state import _file
from runtime_bootstrap import bootstrap, candidates, default_state_root

def provision(observation, *, approved=False, runtime_root=None, state_root=None,
              exports=False, paths=(), discover=candidates, execute=bootstrap):
    if type(approved) is not bool:
        raise ValueError("Explicit approval flag required")
    diag = diagnose(observation)
    if diag["status"] != "activation_candidate" or diag["host"]["capabilities"]["python_execution"]["status"] != "available":
        return {"status":"blocked","action":"verify_local_executor","installed":False}
    root = Path(runtime_root or default_state_root()).expanduser()
    _file(root)
    if state_root is not None:
        _file(state_root)
    found = discover(paths)
    _, _, pre = execute(found, state_root=root, exports=exports, approved=False)
    decision = readiness(diag, pre, exports=exports)
    if decision["status"] == "ready":
        return {"status":"ready","action":"reuse","installed":False,"bootstrap":pre}
    if not approved or pre.get("recovery") != "approval_required":
        return {"status":"blocked","action":decision["next_action"],"installed":False,"bootstrap":pre}
    # Only this explicit action may make one managed provisioning attempt.
    _, _, outcome = execute(found, state_root=root, exports=exports, approved=True)
    result = readiness(diag, outcome, exports=exports)
    if result["status"] == "ready":
        # Re-run without approval; record only fresh readiness, never a consent token.
        checked = select_mode(observation, state_root=state_root, runtime_root=root, exports=exports,
                              candidates=found, bootstrap_call=execute)
        return {"status":checked["status"],"action":"requalified","installed":outcome.get("selection")=="managed_provisioned",
                "bootstrap":outcome,"recheck":checked}
    return {"status":"blocked","action":"inspect_or_choose_fresh_state","installed":False,
            "provisioning_attempted":True,"bootstrap":outcome}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--observations",required=True)
    p.add_argument("--runtime-root");p.add_argument("--state-root")
    p.add_argument("--candidate",action="append",default=[])
    p.add_argument("--exports",action="store_true")
    p.add_argument("--approve-install",action="store_true",help="Explicitly approve one isolated dependency setup attempt")
    a=p.parse_args()
    try:
        result=provision(json.loads(Path(a.observations).read_text(encoding="utf-8")),
                         approved=a.approve_install,runtime_root=a.runtime_root,state_root=a.state_root,
                         exports=a.exports,paths=a.candidate)
        print(json.dumps(result));return 0 if result["status"]=="ready" else 2
    except (OSError,ValueError,KeyError,TypeError):
        print(json.dumps({"status":"blocked","installed":False}));return 2
if __name__=="__main__":raise SystemExit(main())
