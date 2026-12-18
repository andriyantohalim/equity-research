"""Supplemental deployment/host evidence gate for archives containing MCP service code."""
import re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"plugins/equity-research/scripts"))
from mcp_host_evidence import assess as assess_hosts
from mcp_host_evidence import sha

CHECKS=("container_linux_build","container_offline_qualification","container_image_sbom","service_dependency_lock",
        "service_dependency_audit","https_socket_qualification","oauth_discovery_and_authorization",
        "cross_principal_isolation","signed_artifact_retrieval","retention_and_recovery",
        "external_security_review","host_download_ui")
PROTOCOLS=("3.11","3.12")

def template(revision,archive_sha256):
    return {"revision":revision,"archive_sha256":archive_sha256,"image_digest":None,
            "checks":{k:{"status":"unreviewed","reviewer":"","evidence_sha256":None} for k in CHECKS},
            "protocols":{k:{"stdio":"unreviewed","http":"unreviewed","evidence_sha256":None} for k in PROTOCOLS},
            "host_records":[]}

def assess(record,revision,archive_sha256):
    if record is None:return {"status":"blocked","blockers":["MCP deployment and host evidence missing"]}
    if not isinstance(record,dict) or set(record)!=set(template(revision,archive_sha256)) or record["revision"]!=revision or record["archive_sha256"]!=archive_sha256:
        raise ValueError("MCP release evidence does not match staged build")
    if not sha(revision,40) or not sha(archive_sha256):raise ValueError("Exact build identity required")
    blocked=[]
    if not isinstance(record["image_digest"],str) or not re.fullmatch(r"sha256:[0-9a-f]{64}",record["image_digest"]):blocked.append("Reviewed image digest")
    if set(record["checks"])!=set(CHECKS) or set(record["protocols"])!=set(PROTOCOLS):raise ValueError("Incomplete release evidence inventory")
    for key,row in record["checks"].items():
        if not isinstance(row,dict) or row.get("status")!="pass" or not isinstance(row.get("reviewer"),str) or not row["reviewer"].strip() or not sha(row.get("evidence_sha256")):blocked.append(key)
    for py,row in record["protocols"].items():
        if not isinstance(row,dict) or row.get("stdio")!="pass" or row.get("http")!="pass" or not sha(row.get("evidence_sha256")):blocked.append("MCP protocol evidence "+py)
    host=assess_hosts(record["host_records"],revision,archive_sha256)
    if host["status"]!="recorded_candidate":blocked.append("Actual repeated installed-host evidence")
    return {"status":"recorded_candidate" if not blocked else "blocked","blockers":blocked,"hosts":host,
            "scope":"Consistency only. Independent reviewers must inspect actual original evidence; no release authorization."}
