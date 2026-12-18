"""Recheck the installed environment without automatic repair or provisioning."""
import argparse,json
from pathlib import Path
from setup_runtime import select_mode

def repair(observation, *, state_root, runtime_root=None, exports=False, paths=(), select=select_mode):
    result=select(observation,state_root=state_root,runtime_root=runtime_root,exports=exports,candidates=paths)
    if result["status"]=="ready":
        action="continue_existing_research_gates"
    elif result.get("bootstrap",{}).get("recovery")=="approval_required":
        action="offer_explicit_provisioning"
    elif result.get("bootstrap",{}).get("recovery")=="inspect_or_choose_fresh_state":
        action="preserve_failed_environment_choose_fresh_root"
    else:
        action="verify_installation_or_supported_executor"
    return {"status":result["status"],"action":action,"setup":result,"automatic_install":False,
            "automatic_delete":False,"host_acceptance":"not_established"}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--observations",required=True)
    p.add_argument("--state-root",required=True);p.add_argument("--runtime-root")
    p.add_argument("--candidate",action="append",default=[]);p.add_argument("--exports",action="store_true")
    a=p.parse_args()
    try:
        result=repair(json.loads(Path(a.observations).read_text(encoding="utf-8")),state_root=a.state_root,
                      runtime_root=a.runtime_root,exports=a.exports,paths=a.candidate)
        print(json.dumps(result));return 0 if result["status"]=="ready" else 2
    except (OSError,ValueError,KeyError,TypeError):return 2
if __name__=="__main__":raise SystemExit(main())
