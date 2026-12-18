"""Run bundled offline research and record verifiable, local execution evidence.

The receipt is not signed, does not establish source truth, and grants no authority.
"""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from runtime_profile import ROOT
from runtime_qualification import qualify
from installed_identity import identify

COMMANDS=("validate","fundamentals","technical","valuation","valuation-metrics","dividends",
          "competitive","financial-health","advanced-analysis","charts","report","run")

def sha(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):
            h.update(block)
    return h.hexdigest()

def engine_digest():
    h=hashlib.sha256()
    paths=sorted((ROOT/"scripts").glob("*.py"))
    for group in ("policies","schemas","templates"):
        paths.extend(sorted(x for x in (ROOT/group).rglob("*") if x.is_file()))
    for path in paths:
        h.update(path.relative_to(ROOT).as_posix().encode()+b"\0"+bytes.fromhex(sha(path)))
    return h.hexdigest()

def execution_identity():
    package=identify(ROOT)
    return {"plugin_version":package["version"],"package_sha256":package["content_sha256"],
            "policy_sha256":sha(ROOT/"policies/regulatory-content.json"),"engine_sha256":engine_digest()}

def inventory(folder):
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError("Missing or unsafe artifact directory")
    rows=[]
    for path in sorted(folder.rglob("*")):
        if path.is_symlink():
            raise ValueError("Unexpected artifact symlink")
        if path.is_file():
            rows.append({"path":path.relative_to(folder).as_posix(),"sha256":sha(path),"bytes":path.stat().st_size})
    return rows

def run_research(command,source,destination,*,formats="docx,xlsx,pptx,pdf,html",ledger=None,
                 probe=qualify,execute=subprocess.run):
    if command not in COMMANDS or (ledger is not None and command!="report"):
        raise ValueError("Unsupported offline command")
    source=Path(source).resolve(strict=True)
    ledger=Path(ledger).resolve(strict=True) if ledger is not None else None
    destination=Path(destination).expanduser().resolve()
    if destination==ROOT or ROOT in destination.parents:
        raise ValueError("Use a fresh output directory outside the package")
    input_hash=sha(source)
    ledger_hash=sha(ledger) if ledger is not None else None
    identity=execution_identity()
    code_hash=identity["engine_sha256"]
    destination.mkdir(parents=True,exist_ok=False)
    output=destination/"artifacts"
    output.mkdir()
    record={"schema_version":2,**identity,
            "execution_mode":"not_executed","command":command,"python":sys.version.split()[0],
            "engine_sha256":code_hash,"script_sha256":sha(ROOT/"scripts/research.py"),
            "input_sha256":input_hash,"ledger_sha256":ledger_hash,"exit_code":None,
            "status":"blocked","validation_status":"not_checked","artifacts":[],
            "host_acceptance":"not_established","provider_receipts":[],
            "scope":"Local unsigned execution evidence only; no source certification, provider permission or publication authorization."}
    try:
        runtime=probe(exports=command in ("charts","report"))
        record["runtime_profile"]=runtime["profile"]
        if not runtime.get("core_qualified") or (command in ("charts","report") and not runtime.get("export_qualified")):
            return record
        target=output if command in ("charts","report","run") else output/"result.json"
        args=[sys.executable,"-E","-s",str(ROOT/"scripts/research.py"),command,"--input",str(source),"--out",str(target)]
        if command=="report":
            args.extend(["--formats",formats])
            if ledger is not None:args.extend(["--ledger",str(ledger)])
        record["execution_mode"]="bundled_engine"
        result=execute(args,cwd=destination,capture_output=True,text=True,timeout=300,check=False)
        record["exit_code"]=result.returncode
        record["artifacts"]=inventory(output)
        if (sha(source)!=input_hash or (ledger is not None and sha(ledger)!=ledger_hash)
                or execution_identity()!=identity):
            record["status"]="changed_during_execution"
            return record
        gate_path=output/("validation.json" if command=="run" else "manifest.json" if command in ("report","charts") else "result.json")
        if gate_path.is_file():
            data=json.loads(gate_path.read_text(encoding="utf-8"))
            gate=data if command in ("validate","run") else data.get("validation",{})
            status=gate.get("status")
            if status in ("pass","partial","blocked"):
                record["validation_status"]=status
        record["status"]="completed" if result.returncode==0 and record["artifacts"] else "failed"
    except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError):
        record["status"]="failed"
    finally:
        with (destination/"execution-receipt.json").open("x",encoding="utf-8") as f:
            json.dump(record,f,indent=2,sort_keys=True)
            f.write("\n")
    return record

def verify(folder,source,ledger=None):
    folder=Path(folder).resolve()
    path=folder/"execution-receipt.json"
    if path.is_symlink() or not path.is_file():raise ValueError("Unsafe execution receipt")
    record=json.loads(path.read_text(encoding="utf-8"))
    if (record.get("command") not in COMMANDS or record.get("schema_version")!=2 or record.get("status")!="completed"
            or record.get("execution_mode")!="bundled_engine" or record.get("exit_code")!=0
            or any(record.get(k)!=v for k,v in execution_identity().items())
            or record.get("script_sha256")!=sha(ROOT/"scripts/research.py")
            or record.get("input_sha256")!=sha(source)
            or record.get("ledger_sha256")!=(sha(ledger) if ledger is not None else None)
            or record.get("runtime_profile") not in ("full","dev")
            or not record.get("artifacts")
            or record["artifacts"]!=inventory(folder/"artifacts")):
        raise ValueError("Receipt or artifact mismatch")
    return {"status":"hashes_match","scope":"Local unsigned integrity check; not proof of provenance or source truth."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    run=sub.add_parser("run")
    run.add_argument("command",choices=COMMANDS)
    run.add_argument("--input",required=True)
    run.add_argument("--out",required=True)
    run.add_argument("--formats",default="docx,xlsx,pptx,pdf,html")
    run.add_argument("--ledger")
    check=sub.add_parser("verify")
    check.add_argument("--directory",required=True)
    check.add_argument("--input",required=True)
    check.add_argument("--ledger")
    a=p.parse_args()
    try:
        result=run_research(a.command,a.input,a.out,formats=a.formats,ledger=a.ledger) if a.action=="run" else verify(a.directory,a.input,a.ledger)
        print(json.dumps(result,indent=2))
        return 0 if result["status"] in ("completed","hashes_match") else 2
    except (OSError,ValueError,KeyError,TypeError):
        print(json.dumps({"status":"blocked"}))
        return 2

if __name__=="__main__":raise SystemExit(main())
