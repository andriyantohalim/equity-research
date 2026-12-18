"""Explicitly approved, versioned runtime provisioning outside the plugin package."""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from runtime_profile import ROOT, SUPPORTED, REQUIREMENTS, install
from dependency_lock import pins

def identity(root=ROOT, version=None):
    version=tuple(sys.version_info[:2]) if version is None else version
    if version not in SUPPORTED:
        raise ValueError("Use a supported Python 3.11 or 3.12 interpreter")
    label=".".join(map(str,version))
    package=json.loads((root/"plugin.json").read_text(encoding="utf-8"))["version"]
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+",package):
        raise ValueError("Invalid package version")
    lock=root/"constraints"/("runtime-"+label+".txt")
    pins(lock)
    digest=hashlib.sha256()
    # Invalidate on runtime implementation, constraints or policy changes.
    paths=[root/"plugin.json",lock,*(root/n for n in REQUIREMENTS)]
    paths.extend(sorted((root/"scripts").glob("*.py")))
    paths.extend(sorted((root/"policies").rglob("*.json")))
    for path in paths:
        digest.update(path.relative_to(root).as_posix().encode()+b"\0")
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return package+"-py"+label+"-"+digest.hexdigest(),lock

def verify_environment(python,lock,*,run=subprocess.run):
    # Exact pins are version constraints, not signed wheels. The runtime lock excludes developer-only tools.
    cmd=[str(python),"-I","-c","import importlib.metadata as m,json; print(json.dumps({d.metadata['Name']:d.version for d in m.distributions()}))"]
    result=run(cmd,check=True,capture_output=True,text=True,timeout=60)
    from dependency_lock import canonical
    actual={canonical(k):v for k,v in json.loads(result.stdout).items()}
    expected=pins(lock)
    for k,v in actual.items():
        if k not in ("pip","setuptools","wheel") and expected.get(k)!=v:
            raise ValueError("Installed dependency differs from reviewed constraints")
    run([str(python),"-I","-m","pip","--isolated","check"],check=True,capture_output=True,text=True,timeout=60)
    run([str(python),"-I",str(ROOT/"scripts/runtime_profile.py"),"doctor","--require","full"],check=True,capture_output=True,text=True,timeout=60)
    return actual

def provision(state_root,approved=False,*,root=ROOT,installer=install,verify=verify_environment):
    root=Path(root).resolve()
    state=Path(state_root).expanduser().resolve()
    if state==root or root in state.parents or state in root.parents:
        raise ValueError("Choose a dedicated state directory outside the package")
    key,lock=identity(root)
    folder=state/"environments"/key
    if folder.resolve()!=folder:
        raise ValueError("Managed runtime directory must not be a symlink")
    target=folder/"venv"
    marker=folder/"qualified.json"
    python=target/("Scripts/python.exe" if sys.platform=="win32" else "bin/python")
    if folder.exists():
        if not marker.is_file() or marker.is_symlink() or target.is_symlink():
            raise ValueError("Incomplete environment; choose a new state root or remove the failed environment explicitly")
        prior=json.loads(marker.read_text(encoding="utf-8"))
        observed=verify(python,lock)
        if prior!={"identity":key,"dependencies":observed}:
            raise ValueError("Managed environment changed; explicit recovery required")
        return python,"reused"
    if not approved:
        raise ValueError("New installation requires explicit --install approval")
    folder.mkdir(parents=True,exist_ok=False,mode=0o700)
    installer("full",target,True,lock)
    observed=verify(python,lock)
    with marker.open("x",encoding="utf-8") as f:
        json.dump({"identity":key,"dependencies":observed},f,sort_keys=True)
    return python,"created"

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state-root",required=True)
    parser.add_argument("--install",action="store_true")
    parser.add_argument("--show-selected",action="store_true")
    args=parser.parse_args()
    try:
        python,status=provision(args.state_root,args.install)
        result={"status":status,"profile":"full","host_acceptance":"not_established"}
        if args.show_selected:result["selected_python"]=str(python)
        print(json.dumps(result))
        return 0
    except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError):
        print(json.dumps({"status":"blocked","action":"Use a supported interpreter and reviewed constraints; inspect or explicitly replace incomplete environment."}))
        return 2

if __name__=="__main__":raise SystemExit(main())
