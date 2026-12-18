"""Verified local report generation and bounded artifact retrieval by opaque ID."""
import base64,hashlib
from service_analytics import snapshot_path
from service_review import reviewed
from service_contracts import MAX_ARTIFACT,new_id,session_id,response
from scoped_export import SUFFIX

MAX_REPORTS=8
CHUNK=65536

def _bytes(row,key,fmt):
    directory=row["folder"]/key
    path=directory/("research"+SUFFIX[fmt])
    if directory.is_symlink() or path.is_symlink() or not path.is_file() or path.stat().st_size>MAX_ARTIFACT:
        raise ValueError("Artifact unavailable or exceeds bounds")
    with path.open("rb") as stream:data=stream.read(MAX_ARTIFACT+1)
    if not data or len(data)>MAX_ARTIFACT:raise ValueError("Invalid artifact length")
    return data

def generate(backend,row,review_id):
    entry=reviewed(row,review_id)
    source=snapshot_path(row)
    if row.get("report_attempts",0)>=MAX_REPORTS:raise ValueError("Report capacity reached")
    row["report_attempts"]=row.get("report_attempts",0)+1
    key=new_id();fmt=entry["format"]
    result=backend.generate(source,row["folder"]/key,entry["request"],fmt=fmt,evidence=entry["evidence"])
    if result.get("status")!="hashes_match" or result.get("delivery_state")!="verified_engine_artifact":
        return response("blocked",delivery_state="withheld",error="report_unverified")
    data=_bytes(row,key,fmt)
    digest=hashlib.sha256(data).hexdigest()
    if result.get("artifact_sha256")!=digest:raise ValueError("Artifact changed")
    row["reports"][key]={"review_id":review_id,"format":fmt,"sha256":digest,"bytes":len(data),
                         "receipt_sha256":result["receipt_sha256"]}
    return response("completed",report_id=key,format=fmt,artifact_sha256=digest,bytes=len(data),
                    receipt_sha256=result["receipt_sha256"],delivery_state="verified_engine_artifact",
                    scope="local_unsigned_integrity")

def verify(backend,row,key):
    key=session_id(key);entry=row["reports"].get(key)
    if not entry:raise ValueError("Unknown report")
    review=reviewed(row,entry["review_id"])
    result=backend.verify(snapshot_path(row),row["folder"]/key,review["request"],fmt=entry["format"],evidence=review["evidence"])
    if result.get("status")!="hashes_match" or result.get("delivery_state")!="verified_engine_artifact" or result.get("artifact_sha256")!=entry["sha256"] or result.get("receipt_sha256")!=entry["receipt_sha256"]:
        return response("blocked",delivery_state="withheld",error="report_unverified")
    return response("hashes_match",report_id=key,artifact_sha256=entry["sha256"],receipt_sha256=entry["receipt_sha256"],
                    delivery_state="verified_engine_artifact",scope="local_unsigned_integrity")

def retrieve(row,key,offset=0):
    key=session_id(key);entry=row["reports"].get(key)
    if not entry or type(offset) is not int or not 0<=offset<entry["bytes"]:raise ValueError("Invalid report or chunk offset")
    data=_bytes(row,key,entry["format"])
    if len(data)!=entry["bytes"] or hashlib.sha256(data).hexdigest()!=entry["sha256"]:raise ValueError("Artifact changed")
    end=min(len(data),offset+CHUNK)
    return response("hashes_match",report_id=key,filename="research"+SUFFIX[entry["format"]],
                    encoding="base64",offset=offset,next_offset=end if end<len(data) else None,
                    total_bytes=len(data),artifact_sha256=entry["sha256"],
                    data=base64.b64encode(data[offset:end]).decode("ascii"))
