"""Read-only recovery diagnosis for local managed environments; never deletes or installs."""
import argparse
import json
import subprocess
from pathlib import Path
from managed_runtime import identity,verify_environment
from runtime_profile import ROOT
import sys

def assess(state_root,*,root=ROOT,identify=identity,verify=verify_environment):
    root=Path(root).resolve()
    state=Path(state_root).expanduser().resolve()
    def result(status,action):
        return {"status":status,"action":action,"automatic_install":False,
                "automatic_delete":False,"host_acceptance":"not_established"}
    if state==root or root in state.parents or state in root.parents:
        return result("unsafe_state_root","Choose a dedicated state directory outside the package.")
    try:
        key,lock=identify(root)
    except (ValueError,OSError,KeyError,TypeError):
        return result("runtime_or_package_unavailable","Select a supported trusted interpreter and restore missing official package resources.")
    folder=state/"environments"/key
    target=folder/"venv"
    marker=folder/"qualified.json"
    if folder.resolve()!=folder or target.is_symlink() or marker.is_symlink():
        return result("unsafe_environment","Do not execute or follow the managed environment; choose a fresh trusted state root.")
    if not folder.exists():
        return result("setup_required","Use managed_runtime.py --install only after explicit approval.")
    if not marker.is_file():
        return result("incomplete_environment","Preserve failed files; choose a fresh state root for approved setup.")
    try:
        prior=json.loads(marker.read_text(encoding="utf-8"))
        python=target/("Scripts/python.exe" if sys.platform=="win32" else "bin/python")
        if not python.is_file() or prior!={"identity":key,"dependencies":verify(python,lock)}:
            return result("changed_environment","Use a fresh state root for approved setup; do not overwrite or silently repair.")
    except (ValueError,OSError,KeyError,TypeError,subprocess.SubprocessError):
        return result("changed_environment","Use a fresh state root for approved setup; do not overwrite or silently repair.")
    return result("reusable_candidate","Rerun runtime qualification before research; no host acceptance implied.")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--state-root",required=True)
    a=p.parse_args()
    result=assess(a.state_root)
    print(json.dumps(result,indent=2))
    return 0 if result["status"]=="reusable_candidate" else 2

if __name__=="__main__":raise SystemExit(main())
