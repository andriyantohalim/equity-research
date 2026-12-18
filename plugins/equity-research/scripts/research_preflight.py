"""Actual offline runtime preflight for the host-facing research path."""
import argparse
import json
from pathlib import Path
from regulatory_guard import require_policy
from runtime_qualification import qualify
from execution_receipt import engine_digest
from runtime_profile import ROOT

def preflight(*,exports=False):
    require_policy()
    runtime=qualify(exports=exports)
    core=runtime.get("core_qualified") is True and runtime.get("execution",{}).get("fundamentals")=="pass"
    ready=core and (not exports or runtime.get("export_qualified") is True)
    return {"version":1,"plugin_version":json.loads((ROOT/"plugin.json").read_text())["version"],
            "engine_sha256":engine_digest(),"status":"ready" if ready else "blocked",
            "execution_level":"engine_candidate" if ready else "skills_guided_only",
            "runtime":{k:v for k,v in runtime.items() if k!="package_root"},
            "exports_requested":exports,"rating":"NO_RATING","host_acceptance":"not_established"}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--exports",action="store_true");p.add_argument("--out",required=True);a=p.parse_args()
    try:
        result=preflight(exports=a.exports)
        with Path(a.out).open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
        return 0 if result["status"]=="ready" else 2
    except (OSError,ValueError,KeyError,TypeError):return 2
if __name__=="__main__":raise SystemExit(main())
