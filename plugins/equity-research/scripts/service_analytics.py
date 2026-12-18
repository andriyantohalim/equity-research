"""Qualified analytics with immutable session inputs and bounded output."""
from research import read
from guardrail_engine import digest
from service_contracts import bounded,new_id,session_id,response
from research_session import verify_session

MAX_ANALYSES=8

def snapshot_path(row):
    if row["state"]!="validated":raise ValueError("Validated session required")
    source=row["folder"]/"snapshot.json"
    if source.is_symlink() or digest(read(source))!=row["snapshot_sha256"]:
        raise ValueError("Stored snapshot changed")
    return source

def run(backend,row,request):
    if "advanced-analysis" in request.commands:
        raise ValueError("Advanced scope requires trusted user acknowledgement not implemented over MCP")
    if row.get("analysis_attempts",0)>=MAX_ANALYSES:raise ValueError("Analysis capacity reached")
    source=snapshot_path(row);key=new_id()
    row["analysis_attempts"]=row.get("analysis_attempts",0)+1
    dest=row["folder"]/key
    record=backend.analyze(source,dest,list(request.commands))
    if record.get("status")!="hashes_match":
        return response("blocked",error="engine_execution_unverified")
    observed=verify_session(source,dest,list(request.commands))
    row["analyses"][key]={"commands":request.commands,"session_sha256":observed["session_sha256"]}
    return response("completed",analysis_id=key,commands=list(request.commands),
                    session_sha256=observed["session_sha256"],execution_level="engine_executed")

def result(row,key,command):
    key=session_id(key)
    entry=row["analyses"].get(key)
    if not entry or command not in entry["commands"]:raise ValueError("Unknown calculation")
    source=snapshot_path(row);dest=row["folder"]/key
    observed=verify_session(source,dest,list(entry["commands"]))
    if observed["session_sha256"]!=entry["session_sha256"]:raise ValueError("Analysis changed")
    data=bounded(read(dest/command/"artifacts/result.json"))
    return response("hashes_match",analysis_id=key,command=command,result=data,
                    session_sha256=observed["session_sha256"],execution_level="engine_executed")
