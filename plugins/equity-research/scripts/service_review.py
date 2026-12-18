"""Standard research only. Existing canonical evidence and quality policies remain authoritative."""
from capability_gate import configure
from scoped_report import scope_for
from research_quality_gate import quality
from output_guard import ensure_safe_output
from security_guard import scan
from guardrail_engine import digest
from research import read
from service_analytics import snapshot_path
from service_contracts import bounded,new_id,session_id,response

MAX_REVIEWS=8

def review(row,request,evidence=None):
    if len(row["reviews"])>=MAX_REVIEWS:raise ValueError("Review capacity reached")
    snapshot=read(snapshot_path(row));ensure_safe_output(snapshot,None)
    config=configure("standard_research",list(request.features),scope_for(snapshot,request.format))
    if evidence is not None:
        evidence=bounded(evidence)
        if scan(evidence):raise ValueError("Unsafe supplied evidence")
    assessment=quality(snapshot,config,evidence)
    if assessment["status"]=="blocked":
        return response("blocked",quality=assessment)
    key=new_id()
    row["reviews"][key]={"request":config,"format":request.format,"evidence":evidence,
                         "quality_sha256":digest(assessment),"snapshot_sha256":row["snapshot_sha256"]}
    return response("completed",review_id=key,quality=assessment,independent_review="not_established")

def reviewed(row,key):
    entry=row["reviews"].get(session_id(key))
    if entry is None:raise ValueError("Unknown review")
    snapshot=read(snapshot_path(row))
    assessment=quality(snapshot,entry["request"],entry["evidence"])
    if assessment["status"]=="blocked" or entry["quality_sha256"]!=digest(assessment) or entry["snapshot_sha256"]!=row["snapshot_sha256"]:
        raise ValueError("Review binding changed")
    return entry
