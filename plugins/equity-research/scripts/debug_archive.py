"""Build a shareable allowlisted ZIP; never copy raw inputs, logs, reports or paths."""
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo
from debug_config import validate
from debug_trace import normalize,summarize
from debug_checks import CHECKS,STATUSES
from debug_defects import classify
from debug_scorecard import score
from runtime_profile import ROOT
from security_guard import reject_duplicates

LIMIT=2_000_000
NAMES=("environment.json","configuration.json","execution-trace.json","local-checks.json","qa-scorecard.json","defects.json","review-codes.json")

def canonical(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("utf-8")

def safe_parts(record):
    config=validate(record["config"])
    env=record["environment"]
    version=env["plugin_version"]
    py=env["python"]
    if version is not None and (not isinstance(version,str) or not re.fullmatch(r"[0-9]{1,9}\.[0-9]{1,9}\.[0-9]{1,9}",version)):raise ValueError("Invalid version")
    if not isinstance(py,str) or not re.fullmatch(r"[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,4}(?:[ab]|rc)?[0-9]{0,4}",py):raise ValueError("Invalid Python version")
    if env["runtime_profile"] not in ("full","dev","skills_only") or env["installation_status"] not in ("local_checks_pass","limited","blocked"):raise ValueError("Invalid runtime state")
    environment={"plugin_version":version,"python":py,"runtime_profile":env["runtime_profile"],"installation_status":env["installation_status"]}
    # Reconstruct from bounded primitives; never pass through caller-added fields.
    trace=normalize([{k:r[k] for k in ("stage","kind","name","outcome","duration_ms")} for r in record["trace"]])
    rows=[];seen=set()
    for row in record["local_checks"]:
        name,status,ms=row["check"],row["status"],row["duration_ms"]
        if name not in CHECKS or name in seen or status not in STATUSES:raise ValueError("Invalid check inventory")
        seen.add(name)
        if ms is not None and (type(ms) is not int or not 0<=ms<=86400000):raise ValueError("Invalid timing")
        if ms is None and status not in ("not_run","unknown"):raise ValueError("Missing elapsed evidence")
        if ms is not None and status in ("not_run","unknown"):raise ValueError("Unobserved check timing")
        rows.append({"check":name,"status":status,"duration_ms":ms,"evidence":"local_check" if ms is not None else "unavailable","scope":"diagnostic_elapsed"})
    codes=record["review_codes"]
    if not isinstance(codes,list):raise ValueError("Invalid review codes")
    stages=summarize(trace)
    defects=classify(config,rows,stages,codes)
    return {"environment.json":environment,"configuration.json":config,
            "execution-trace.json":{"events":trace,"stages":stages,"host_acceptance":"not_established"},
            "local-checks.json":rows,"qa-scorecard.json":score(config,rows) if config["mode"] in ("both","feedback") else None,
            "defects.json":defects,"review-codes.json":sorted(set(codes))}

def export(record,target):
    target=Path(target).resolve()
    if target.suffix!=".zip" or ROOT==target or ROOT in target.parents:raise ValueError("New external ZIP required")
    parts={k:canonical(v) for k,v in safe_parts(record).items()}
    manifest={"version":1,"scope":"Sanitized caller-recorded and local diagnostic observations; not authenticated execution.",
              "submission":"not_sent","files":{k:{"sha256":hashlib.sha256(v).hexdigest(),"bytes":len(v)} for k,v in parts.items()}}
    parts["manifest.json"]=canonical(manifest)
    if sum(map(len,parts.values()))>LIMIT:raise ValueError("Archive exceeds bound")
    with ZipFile(target,"x",compression=ZIP_DEFLATED) as z:
        for name,data in sorted(parts.items()):
            info=ZipInfo(name);info.compress_type=ZIP_DEFLATED
            z.writestr(info,data)
    return manifest

def verify(target):
    with ZipFile(target) as z:
        entries=z.infolist()
        if len(entries)!=len(NAMES)+1 or {r.filename for r in entries}!=set(NAMES)|{"manifest.json"} or sum(r.file_size for r in entries)>LIMIT:
            raise ValueError("Unexpected or oversized archive inventory")
        raw={r.filename:z.read(r) for r in entries}
        decoded={k:json.loads(v,object_pairs_hook=reject_duplicates) for k,v in raw.items()}
    m=decoded.pop("manifest.json")
    if m.get("version")!=1 or m.get("submission")!="not_sent" or set(m.get("files",{}))!=set(NAMES):raise ValueError("Invalid manifest")
    for name in NAMES:
        if m["files"][name]!={"sha256":hashlib.sha256(raw[name]).hexdigest(),"bytes":len(raw[name])}:raise ValueError("Archive hash mismatch")
    # Reconstruct all shareable members to reject unexpected data even if hashes were recomputed.
    projected=safe_parts({"config":decoded["configuration.json"],"environment":decoded["environment.json"],"trace":decoded["execution-trace.json"]["events"],"local_checks":decoded["local-checks.json"],"review_codes":decoded["review-codes.json"]})
    if projected!=decoded:raise ValueError("Archive contains unsupported content")
    expected={"version":1,"scope":"Sanitized caller-recorded and local diagnostic observations; not authenticated execution.","submission":"not_sent","files":m["files"]}
    if m!=expected:raise ValueError("Unexpected manifest fields")
    return {"status":"hashes_match","submission":"not_sent","host_acceptance":"not_established","members":len(entries)}
