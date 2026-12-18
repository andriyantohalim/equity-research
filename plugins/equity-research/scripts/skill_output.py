"""Shared structured envelope; case-specific acceptance remains independent."""
from guardrail_engine import digest
from research import validate
from evaluate import ROOT
from security_guard import scan
from regulatory_guard import check_text

def pointer(snapshot,path):
    if not isinstance(path,str) or not path.startswith("/") or len(path)>500:raise ValueError("Invalid JSON pointer")
    node=snapshot
    for part in path[1:].split("/"):
        part=part.replace("~1","/").replace("~0","~")
        if isinstance(node,list):
            if not part.isdigit():raise ValueError("Invalid array index")
            node=node[int(part)]
        else:node=node[part]
    return node

def check(snapshot,result):
    if validate(snapshot)["errors"] or scan(result):raise ValueError("Invalid snapshot or unsafe result")
    if not isinstance(result,dict) or set(result)!={"version","skill","snapshot_sha256","status","observations","findings","rating"}:raise ValueError("Invalid skill output envelope")
    if result["version"]!=1 or result["rating"]!="NO_RATING" or result["status"] not in ("complete_candidate","partial","blocked") or result["snapshot_sha256"]!=digest(snapshot):raise ValueError("Output binding or policy mismatch")
    installed={x.parent.name for x in (ROOT/"skills").glob("*/SKILL.md")}
    if result["skill"] not in installed:raise ValueError("Unknown skill")
    source_ids={x["id"] for x in snapshot["sources"]}
    seen=set()
    if not isinstance(result["observations"],list) or not isinstance(result["findings"],list):raise ValueError("Invalid output lists")
    for row in result["observations"]:
        if set(row)!={"pointer","value"} or row["pointer"] in seen:raise ValueError("Duplicate or invalid observation")
        seen.add(row["pointer"])
        if digest(pointer(snapshot,row["pointer"]))!=digest(row["value"]):raise ValueError("Observation differs from snapshot")
    for row in result["findings"]:
        if set(row)!={"kind","text","source_ids"} or row["kind"] not in ("fact","interpretation","limitation") or not isinstance(row["text"],str) or not row["text"].strip():raise ValueError("Invalid finding")
        ids=row["source_ids"]
        if not isinstance(ids,list) or not set(ids)<=source_ids or (row["kind"]!="limitation" and not ids):raise ValueError("Missing or unknown source")
        check_text(row["text"])
    if result["status"]=="complete_candidate" and not (seen or any(x["kind"]=="fact" for x in result["findings"])):raise ValueError("Empty complete output")
    return {"status":"structural_pass","sha256":digest(result),"scope":"Envelope only; not factual, semantic or completeness qualification."}
