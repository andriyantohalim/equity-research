"""Select a trusted qualified local interpreter; never fall back silently."""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from runtime_profile import ROOT, SUPPORTED

def probe(candidate, *, run=subprocess.run):
    path=Path(candidate)
    if not path.is_absolute() or not path.is_file():
        return {"status":"unavailable"}
    try:
        result=run([str(path), "-I", str(ROOT/"scripts/runtime_profile.py"), "doctor",
                    "--require", "full"], capture_output=True, text=True, timeout=45, check=False)
        data=json.loads(result.stdout)
        version=tuple(int(v) for v in data["python"].split(".")[:2])
        if (result.returncode==0 and version in SUPPORTED and data["supported_python"] is True
                and data["package_available"] is True and data["profile"] in ("full","dev")):
            return {"status":"qualified_candidate","python":data["python"],"profile":data["profile"]}
        return {"status":"limited","python":data.get("python"),"profile":data.get("profile")}
    except (OSError,ValueError,KeyError,TypeError,subprocess.TimeoutExpired):
        return {"status":"unavailable"}

def discover(*, executable=sys.executable, environ=None, platform=sys.platform):
    """Opt-in discovery from the caller's absolute PATH and standard install locations.

    Do not scan arbitrary directories, use the current directory, or execute a
    Windows launcher. A caller can supply trusted explicit paths on any host.
    Preserve venv paths rather than resolving their interpreter symlinks.
    """
    env=os.environ if environ is None else environ
    candidates=[executable]
    if env.get("VIRTUAL_ENV") and Path(env["VIRTUAL_ENV"]).is_absolute():
        candidates.append(str(Path(env["VIRTUAL_ENV"])/("Scripts/python.exe" if platform=="win32" else "bin/python")))
    directories=[x for x in env.get("PATH","").split(os.pathsep) if x and Path(x).is_absolute()]
    if platform=="darwin":
        directories.extend(("/opt/homebrew/bin","/usr/local/bin"))
    elif platform.startswith("linux"):
        directories.extend(("/usr/local/bin","/usr/bin"))
    for directory in dict.fromkeys(directories):
        for name in ("python3.12","python3.11","python3","python"):
            # Pass an explicit absolute candidate, never search cwd/PATHEXT.
            path=Path(directory)/(name+".exe" if platform=="win32" else name)
            if path.is_file() and os.access(path,os.X_OK):
                candidates.append(str(path))
    return list(dict.fromkeys(candidates))


def select(candidates, *, inspect=probe):
    """Only caller-trusted interpreter paths; no installation."""
    records=[]
    for index,candidate in enumerate(dict.fromkeys(str(x) for x in candidates)):
        result=inspect(candidate)
        records.append({"candidate":index, **result})
        if result["status"]=="qualified_candidate":
            return candidate, {"status":"qualified_candidate","attempts":records,"host_acceptance":"not_established"}
    return None, {"status":"skills_only","attempts":records,"host_acceptance":"not_established",
                  "action":"Use the supported runtime setup with explicit approval, or limit research."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--candidate",action="append",default=[])
    p.add_argument("--discover",action="store_true",help="Trust absolute PATH and standard interpreter locations")
    p.add_argument("--show-selected",action="store_true",help="Include local interpreter path; do not share this output")
    a=p.parse_args()
    candidates=[*a.candidate,*(discover() if a.discover else [sys.executable])]
    selected,receipt=select(candidates)
    if a.show_selected and selected:receipt["selected_python"]=selected
    print(json.dumps(receipt,indent=2))
    return 0 if receipt["status"]=="qualified_candidate" else 2

if __name__=="__main__":raise SystemExit(main())
