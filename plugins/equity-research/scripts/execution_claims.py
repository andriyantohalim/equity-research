"""Exact numeric evidence references, not source verification or semantic review."""
import argparse,json,math,re
from pathlib import Path
from research_session import verify_session,COMMANDS
from security_guard import read_json
from execution_receipt import sha

def resolve(data, pointer):
    # Restricted JSON pointer under calculated data only; no arbitrary file access.
    if not isinstance(pointer,str) or len(pointer)>512 or not pointer.startswith("/data/"):
        raise ValueError("Calculated data pointer required")
    parts=pointer[1:].split("/")
    if len(parts)>16:raise ValueError("Pointer too deep")
    for key in parts:
        if not re.fullmatch(r"[A-Za-z0-9_. -]{1,100}",key):raise ValueError("Invalid pointer token")
        if isinstance(data,list):
            if not re.fullmatch(r"0|[1-9][0-9]{0,5}",key) or int(key)>=len(data):raise ValueError("Invalid array index")
            data=data[int(key)]
        elif isinstance(data,dict) and key in data:data=data[key]
        else:raise ValueError("Missing calculated value")
    return data

def verify_claims(source,folder,commands,claims):
    if not isinstance(claims,list) or not claims or len(claims)>1000:
        raise ValueError("Explicit bounded claims required")
    observed=verify_session(source,folder,commands)
    checked=[];seen=set()
    for claim in claims:
        if not isinstance(claim,dict) or set(claim)!={"command","pointer","value"}:raise ValueError("Exact claim fields required")
        command=claim["command"];pointer=claim["pointer"];value=claim["value"]
        if command not in COMMANDS or command not in commands or type(value) not in (int,float) or not math.isfinite(value):
            raise ValueError("Unsupported calculated claim")
        if (command,pointer) in seen:raise ValueError("Duplicate claim")
        seen.add((command,pointer))
        path=Path(folder)/command/"artifacts/result.json"
        actual=resolve(read_json(path),pointer)
        if type(actual) not in (int,float) or not math.isfinite(actual) or actual!=value:
            raise ValueError("Calculated claim mismatch")
        checked.append(dict(claim,result_sha256=sha(path)))
    return {"status":"verified_local_claims","claims":checked,"session_sha256":observed["session_sha256"],
            "host_acceptance":"not_established","scope":"Exact numeric matches only; units, context, completeness and source authenticity require review."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("input","session","claims"):p.add_argument("--"+k,required=True)
    p.add_argument("--command",action="append",required=True,choices=COMMANDS);a=p.parse_args()
    try:
        result=verify_claims(a.input,a.session,a.command,read_json(a.claims));print(json.dumps(result));return 0
    except (OSError,ValueError,KeyError,TypeError,OverflowError,AttributeError):
        print(json.dumps({"status":"blocked","host_acceptance":"not_established"}));return 2
if __name__=="__main__":raise SystemExit(main())
