"""Discover a supported interpreter and execute actual preflight; Python 3.9-compatible bootstrap.

Automatic discovery uses the current interpreter and standard install paths.
The caller may explicitly trust PATH or supply absolute interpreter paths.
Never execute a shell, arbitrary executable arguments or unapproved installation.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from runtime_launcher import discover
from runtime_profile import ROOT,SUPPORTED
from regulatory_guard import require_policy
from guardrail_engine import load_policy

def candidates(explicit=(),trust_path=False,*,environ=None,platform=sys.platform,executable=sys.executable):
    if any(not Path(x).is_absolute() for x in explicit):raise ValueError("Absolute interpreter candidates required")
    env=dict(os.environ if environ is None else environ) if trust_path else {}
    found=list(dict.fromkeys([*map(str,explicit),*discover(executable=executable,environ=env,platform=platform)]))
    if len(found)>32:raise ValueError("Too many interpreter candidates; use explicit trusted paths")
    return found

def invoke(python,script,args,*,timeout=300):
    if not Path(python).is_absolute():raise ValueError("Absolute interpreter required")
    env={k:v for k,v in os.environ.items() if not k.startswith("PYTHON") and k not in ("EQUITY_RESEARCH_REVIEW_PUBLIC_KEY","EQUITY_RESEARCH_REVIEW_PUBLIC_KEY_SHA256")}
    env["MPLBACKEND"]="Agg"
    return subprocess.run([str(python),"-E","-s",str(ROOT/"scripts"/script),*map(str,args)],
                          cwd=ROOT,env=env,capture_output=True,text=True,timeout=timeout,check=False)

def inspect(python):
    if not Path(python).is_file():return {"status":"unavailable"}
    try:
        proc=invoke(python,"runtime_profile.py",["doctor"],timeout=60)
        d=json.loads(proc.stdout)
        version=tuple(map(int,d["python"].split(".")[:2]))
        supported=version in SUPPORTED and d.get("supported_python") is True
        return {"status":"supported" if supported else "unsupported","python":d["python"],
                "profile":d["profile"],"missing_groups":[k for k,v in d["groups"].items() if not v["available"]]}
    except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError):
        return {"status":"unavailable"}

def actual_preflight(python,exports=False):
    try:
        with tempfile.TemporaryDirectory(prefix="equity-bootstrap-") as tmp:
            path=Path(tmp)/"preflight.json"
            proc=invoke(python,"research_preflight.py",["--out",path,*(["--exports"] if exports else [])],timeout=900)
            d=json.loads(path.read_text(encoding="utf-8"))
            runtime=d["runtime"]
            ready=(proc.returncode==0 and d["status"]=="ready" and runtime["core_qualified"] is True
                   and runtime["execution"]["fundamentals"]=="pass" and d["exports_requested"] is exports
                   and (not exports or runtime["export_qualified"] is True))
            return {"status":"ready" if ready else "blocked","exit_code":proc.returncode,
                    "fundamentals":runtime["execution"]["fundamentals"],"exports":runtime["execution"]["exports"]}
    except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError):
        return {"status":"blocked","exit_code":None}

def select(paths,*,exports=False,probe=inspect,qualify=actual_preflight):
    attempts=[];supported=[]
    for i,path in enumerate(paths):
        observed=probe(path)
        row={"candidate":i,**observed};attempts.append(row)
        if observed["status"]!="supported":continue
        supported.append(path)
        if observed.get("profile") not in ("full","dev"):continue
        q=qualify(path,exports)
        row["qualification"]=q
        if q["status"]=="ready":
            return path,supported,{"status":"ready","attempts":attempts,"host_acceptance":"not_established"}
    return None,supported,{"status":"blocked","attempts":attempts,"host_acceptance":"not_established"}

# Only the supported, audited host-facing entry points may be dispatched.
ENTRYPOINTS={"session":"research_session.py","report":"qualified_report.py"}
SESSION_COMMANDS=("fundamentals","technical","dividends","competitive","financial-health")

def dispatch(python,action,*,source,destination,commands=(),configuration=None,pending=None,reply=None,evidence=None,fmt="pdf",verify=False):
    if action not in ENTRYPOINTS or not source or not destination:raise ValueError("Explicit host-facing input and output required")
    args=["--input",str(Path(source).expanduser().resolve()),"--out",str(Path(destination).expanduser().resolve())]
    if action=="session":
        if not commands or any(c not in SESSION_COMMANDS for c in commands) or configuration or pending or reply or evidence:raise ValueError("Invalid analytical session scope; conditional valuation and advanced scope require configured report")
        for command in commands:args.extend(["--command",command])
    else:
        if not configuration or commands:raise ValueError("Explicit report configuration required")
        args.extend(["--configuration",str(Path(configuration).expanduser().resolve()),"--format",fmt])
        for flag,value in (("--pending",pending),("--reply",reply),("--evidence",evidence)):
            if value is not None:args.extend([flag,str(Path(value).expanduser().resolve())])
    if verify:args.append("--verify")
    proc=invoke(python,ENTRYPOINTS[action],args,timeout=1200)
    result=json.loads(proc.stdout)
    ok=proc.returncode==0 and result.get("status") in ("completed","hashes_match") and result.get("execution_level")=="engine_executed"
    # A created report is not a verified delivery. Reopen it immediately using
    # the same frozen inputs; an explicit --verify can also recheck it later.
    if action=="report" and ok and not verify:
        checked=invoke(python,ENTRYPOINTS[action],args+["--verify"],timeout=1200)
        verification=json.loads(checked.stdout)
        ok=checked.returncode==0 and verification.get("status")=="hashes_match" and verification.get("delivery_state")=="verified_engine_artifact"
        return {"status":"completed" if ok else "blocked","exit_code":checked.returncode,
                "creation":result,"result":verification if ok else {"status":"blocked","delivery_state":"withheld"},
                "host_acceptance":"not_established"}
    if action=="report" and verify:
        ok=ok and result.get("delivery_state")=="verified_engine_artifact" and result.get("status")=="hashes_match"
    return {"status":"completed" if ok else "blocked","exit_code":proc.returncode,
            "result":result if ok else {"status":"blocked","delivery_state":"withheld"},"host_acceptance":"not_established"}

def managed_candidate(python,state_root,*,install=False,call=invoke):
    """Ask a supported base interpreter to validate its exact version-bound environment."""
    if state_root is None:return None,{"status":"state_not_configured"}
    state=Path(state_root).expanduser().resolve()
    if state==ROOT or ROOT in state.parents or state in ROOT.parents:raise ValueError("Dedicated external state required")
    try:
        proc=call(python,"managed_runtime.py",["--state-root",state,"--show-selected",*(["--install"] if install else [])],timeout=1200 if install else 120)
        row=json.loads(proc.stdout)
        if proc.returncode!=0 or row["status"] not in ("created","reused"):
            return None,{"status":"blocked","exit_code":proc.returncode}
        path=Path(row["selected_python"])
        # Preserve venv interpreter symlink, but verify parent path and expected structure.
        relative=path.relative_to(state)
        parts=relative.parts
        tail=("Scripts","python.exe") if sys.platform=="win32" else ("bin","python")
        if len(parts)!=5 or parts[0]!="environments" or parts[2]!="venv" or parts[3:]!=tail or path.parent.resolve()!=path.parent or not path.is_file():
            raise ValueError("Unexpected managed interpreter location")
        return str(path),{"status":row["status"],"exit_code":proc.returncode}
    except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError):
        return None,{"status":"blocked","exit_code":None}

def bootstrap(paths,*,state_root=None,exports=False,approved=False,probe=inspect,qualify=actual_preflight,managed=managed_candidate):
    require_policy();load_policy()
    if approved and state_root is None:raise ValueError('Approved provisioning requires a dedicated state root')
    # Revalidate version-bound managed environments before choosing a global runtime.
    attempts=[];supported=[]
    for i,path in enumerate(paths):
        observed=probe(path)
        row={"candidate":i,**observed};attempts.append(row)
        if observed["status"]!="supported":continue
        supported.append(path)
        if state_root is not None:
            selected,record=managed(path,state_root)
            row["managed"]=record
            if selected:
                result=qualify(selected,exports)
                row["managed_qualification"]=result
                if result["status"]=="ready":
                    return selected,supported,{"status":"ready","selection":"managed_reuse","attempts":attempts,"host_acceptance":"not_established"}
        if observed.get("profile") in ("full","dev"):
            result=qualify(path,exports);row["qualification"]=result
            if result["status"]=="ready":
                return path,supported,{"status":"ready","selection":"existing_runtime","attempts":attempts,"host_acceptance":"not_established"}
    receipt={"status":"blocked","attempts":attempts,"host_acceptance":"not_established",
             "recovery":"supported_interpreter_required" if not supported else "approval_required" if state_root is not None else "state_root_required",
             "automatic_delete":False}
    if approved and supported:
        # One explicitly approved setup attempt; preserve any failed environment.
        selected,record=managed(supported[0],state_root,install=True)
        receipt["provisioning"]=record
        if selected:
            observed=qualify(selected,exports)
            receipt["post_install_qualification"]=observed
            if observed["status"]=="ready":
                receipt.update(status="ready",selection="managed_provisioned",recovery="completed")
                return selected,supported,receipt
        receipt["recovery"]="inspect_or_choose_fresh_state"
    return None,supported,receipt

def default_state_root(*,platform=sys.platform,home=None):
    home=Path.home() if home is None else Path(home)
    if not home.is_absolute():raise ValueError("Absolute home directory required")
    if platform=="darwin":return home/"Library/Application Support/EquityResearch/runtime"
    if platform=="win32":return home/"AppData/Local/EquityResearch/runtime"
    return home/".local/state/equity-research/runtime"

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--candidate",action="append",default=[]);p.add_argument("--trust-path",action="store_true")
    p.add_argument("--exports",action="store_true");p.add_argument("--show-selected",action="store_true")
    p.add_argument("--state-root",help="Dedicated persistent external state directory; defaults to user-local state")
    p.add_argument("--install",action="store_true",help="Explicitly approve one isolated dependency provisioning attempt")
    p.add_argument("--action",choices=("doctor","session","report"),default="doctor")
    p.add_argument("--input");p.add_argument("--out");p.add_argument("--command",action="append",default=[])
    p.add_argument("--configuration");p.add_argument("--pending");p.add_argument("--reply");p.add_argument("--evidence")
    p.add_argument("--format",default="pdf");p.add_argument("--verify",action="store_true")
    a=p.parse_args(argv)
    try:
        selected,_,receipt=bootstrap(candidates(a.candidate,a.trust_path),state_root=a.state_root or default_state_root(),exports=a.exports or a.action=="report",approved=a.install)
        if a.show_selected and selected:receipt["selected_python"]=selected
        if selected and a.action!="doctor":
            delivered=dispatch(selected,a.action,source=a.input,destination=a.out,commands=a.command,
                               configuration=a.configuration,pending=a.pending,reply=a.reply,evidence=a.evidence,fmt=a.format,verify=a.verify)
            receipt["delivery"]=delivered
        delivery=receipt.get("delivery",{})
        receipt["delivery_state"]=("runtime_ready_only" if selected and a.action=="doctor" else delivery.get("result",{}).get("delivery_state","engine_session_completed") if delivery.get("status")=="completed" else "withheld")
        print(json.dumps(receipt,indent=2))
        return 0 if selected and (a.action=="doctor" or receipt["delivery"]["status"]=="completed") else 2
    except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError):
        print(json.dumps({"status":"blocked","delivery_state":"withheld","host_acceptance":"not_established"}));return 2
if __name__=="__main__":raise SystemExit(main())
