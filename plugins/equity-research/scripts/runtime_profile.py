"""Explicit, portable runtime capability and dependency profiles."""
import argparse
import importlib
import json
import subprocess
import sys
import venv
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SUPPORTED=((3,11),(3,12))
REQUIREMENTS=("requirements-reporting.txt","requirements-guardrails.txt")
DEV_REQUIREMENTS=REQUIREMENTS+("requirements-testing.txt",)
MODULES={"reporting":("matplotlib","docx","xlsxwriter","pptx","reportlab","pypdf","jinja2","PIL","scipy","mplfinance","pandas","numpy"),
         "guardrails":("pandas_market_calendars","cryptography","jsonschema","referencing","tzdata"),
         "testing":("hypothesis","pypdfium2")}

def doctor(root=ROOT, importer=importlib.import_module):
    groups={}
    for group,names in MODULES.items():
        missing=[]
        for name in names:
            try:
                importer(name)
            except Exception:
                missing.append(name)
        groups[group]={"available":not missing,"missing":missing}
    supported=tuple(sys.version_info[:2]) in SUPPORTED
    package=(root/"plugin.json").is_file() and (root/"policies/regulatory-content.json").is_file()
    full=supported and package and all(groups[k]["available"] for k in ("reporting","guardrails"))
    dev=full and groups["testing"]["available"]
    return {"python":sys.version.split()[0],"supported_python":supported,"package_root":str(root),
            "package_available":package,"groups":groups,"profile":"dev" if dev else "full" if full else "skills_only",
            "live_data":"not_checked","host_permissions":"not_checked","scope":"Import diagnostics only; not host acceptance or source verification."}

def install(profile, target, approved=False, constraints=None):
    if profile not in ("full","dev"):
        raise ValueError("Invalid runtime profile")
    if not approved:
        raise ValueError("Installation requires explicit --install approval")
    if tuple(sys.version_info[:2]) not in SUPPORTED:
        raise ValueError("Python 3.11 or 3.12 is required")
    target=Path(target).expanduser().resolve()
    if target.exists():
        raise ValueError("Choose a new virtual environment path")
    requirements=DEV_REQUIREMENTS if profile=="dev" else REQUIREMENTS
    paths=[ROOT/name for name in requirements]
    if not all(path.is_file() for path in paths):
        raise ValueError("Required files missing; developer profile requires a source checkout")
    if constraints is None:
        version=".".join(map(str,sys.version_info[:2]))
        constraints=ROOT/"constraints"/(("runtime-" if profile=="full" else "ci-")+version+".txt")
    constraints=Path(constraints).resolve()
    if not constraints.is_file():
        raise ValueError("Reviewed constraints file required")
    venv.EnvBuilder(with_pip=True).create(target)
    python=target/("Scripts/python.exe" if sys.platform=="win32" else "bin/python")
    cmd=[str(python),"-I","-m","pip","--isolated","install"]
    for path in paths:
        cmd.extend(["-r",str(path)])
    cmd.extend(["-c",str(constraints),"--only-binary=:all:"])
    subprocess.run(cmd,check=True,timeout=900)
    subprocess.run([str(python),"-I","-m","pip","--isolated","check"],check=True,timeout=60)
    subprocess.run([str(python),"-I",str(Path(__file__).resolve()),"doctor","--require",profile],check=True,timeout=60)
    return str(python)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    d=sub.add_parser("doctor")
    d.add_argument("--require",choices=("full","dev"))
    s=sub.add_parser("setup")
    s.add_argument("--profile",choices=("full","dev"),required=True)
    s.add_argument("--venv",required=True)
    s.add_argument("--install",action="store_true")
    s.add_argument("--constraints")
    args=parser.parse_args()
    try:
        if args.command=="doctor":
            result=doctor()
            print(json.dumps(result,indent=2))
            accepted={"full":("full","dev"),"dev":("dev",)}
            return 2 if args.require and result["profile"] not in accepted[args.require] else 0
        print(install(args.profile,args.venv,args.install,args.constraints))
        return 0
    except (ValueError,OSError,subprocess.SubprocessError) as exc:
        print("Runtime setup blocked:",exc,file=sys.stderr)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
