"""Host-facing offline execution entry point; no provider discovery or advisory output."""
import argparse
import json
from pathlib import Path
from research import read,validate
from security_guard import scan
from output_guard import ensure_safe_output
from research_preflight import preflight
from execution_receipt import run_research,verify,engine_digest,sha
from runtime_profile import ROOT
from guardrail_engine import digest
from execution_state import advance, require_complete, SESSION

COMMANDS=("fundamentals","technical","valuation","valuation-metrics","dividends","competitive","financial-health","advanced-analysis")

def execute(source,destination,commands,*,exports=False):
    if not isinstance(commands,list) or not commands or len(set(commands))!=len(commands) or any(c not in COMMANDS for c in commands):
        raise ValueError("Explicit supported analytical commands required")
    source=Path(source).resolve(strict=True);destination=Path(destination).resolve()
    if ROOT==destination or ROOT in destination.parents:raise ValueError("External output directory required")
    snapshot=read(source)
    if validate(snapshot)["errors"] or scan(snapshot):raise ValueError("Invalid or unsafe input")
    ensure_safe_output(snapshot,None)
    destination.mkdir(parents=True,exist_ok=False)
    result={"version":1,"status":"blocked","execution_level":"skills_guided_only","rating":"NO_RATING",
            "snapshot_sha256":digest(snapshot),"input_sha256":sha(source),"engine_sha256":engine_digest(),"commands":{},"execution_states":["requested","inputs_validated"]}
    try:
        observed=preflight(exports=exports)
        result["preflight"]=observed
        if observed["status"]!="ready":return result
        advance(result["execution_states"],"runtime_qualified",SESSION)
        for command in commands:
            folder=destination/command
            record=run_research(command,source,folder,probe=lambda **kw:observed["runtime"])
            result["commands"][command]={"status":record["status"],"receipt_sha256":sha(folder/"execution-receipt.json")}
            if record["status"]!="completed":return result
            verify(folder,source)
        if sha(source)!=result["input_sha256"] or engine_digest()!=result["engine_sha256"]:return result
        advance(result["execution_states"],"engines_verified",SESSION)
        result.update(status="completed",execution_level="engine_executed")
    finally:
        if result["status"]!="completed":advance(result["execution_states"],"blocked",SESSION)
        with (destination/"session.json").open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
    return result

def verify_session(source,destination,commands,*,exports=False):
    """Check actual local receipt/artifact bindings, never authenticate host claims."""
    source=Path(source).resolve(strict=True);folder=Path(destination).resolve(strict=True)
    from security_guard import read_json
    record=read_json(folder/"session.json")
    if (record.get("version")!=1 or record.get("status")!="completed"
        or record.get("execution_level")!="engine_executed" or record.get("rating")!="NO_RATING"
        or record.get("snapshot_sha256")!=digest(read(source))
        or record.get("input_sha256")!=sha(source) or record.get("engine_sha256")!=engine_digest()
        or set(record.get("commands",{}))!=set(commands) or not commands
        or any(c not in COMMANDS for c in commands)
        or record.get("preflight",{}).get("status")!="ready"
        or record["preflight"].get("engine_sha256")!=record["engine_sha256"]
        or record["preflight"].get("runtime",{}).get("core_qualified") is not True
        or (exports and (record["preflight"].get("exports_requested") is not True or record["preflight"]["runtime"].get("export_qualified") is not True))):
        raise ValueError("Session binding or required command mismatch")
    require_complete(record.get("execution_states"),SESSION)
    for command in commands:
        path=folder/command
        if path.is_symlink():raise ValueError("Unsafe command directory")
        entry=record["commands"][command]
        receipt=read_json(path/"execution-receipt.json")
        if entry!={"status":"completed","receipt_sha256":sha(path/"execution-receipt.json")} or receipt.get("command")!=command:
            raise ValueError("Command receipt mismatch")
        verify(path,source)
        data=read_json(path/"artifacts/result.json")
        if data.get("validation",{}).get("status") not in ("pass","partial") or data["validation"].get("errors")!=[] or "data" not in data:
            raise ValueError("Missing valid calculated result")
    return {"status":"hashes_match","execution_level":"engine_executed","session_sha256":sha(folder/"session.json"),
            "scope":"Local unsigned evidence; independent verification not established."}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--input",required=True);p.add_argument("--out",required=True)
    p.add_argument("--command",choices=COMMANDS,action="append",required=True);p.add_argument("--verify",action="store_true");a=p.parse_args()
    try:
        result=verify_session(a.input,a.out,a.command) if a.verify else execute(a.input,a.out,a.command)
        print(json.dumps(result,indent=2))
        return 0 if result["status"] in ("completed","hashes_match") else 2
    except (OSError,ValueError,KeyError,TypeError,AttributeError):
        print(json.dumps({"status":"blocked","rating":"NO_RATING"}));return 2
if __name__=="__main__":raise SystemExit(main())
