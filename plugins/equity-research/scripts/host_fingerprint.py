"""Read-only host observation normalization; never infer host permissions."""
import hashlib
import json
import re
from host_capabilities import HOSTS, CAPABILITIES, STATES

ROUTES = ("desktop_marketplace", "local_package", "account_zip", "managed_marketplace", "cli", "unknown")
EXTRA = ("package_discovery", "remote_mcp", "onboarding_ui")

def fingerprint(record):
    if not isinstance(record, dict) or record.get("host") not in HOSTS:
        raise ValueError("Unknown host")
    if record.get("install_route") not in ROUTES:
        raise ValueError("Unknown installation route")
    caps = record.get("capabilities")
    if not isinstance(caps, dict) or set(caps) != set(CAPABILITIES + EXTRA):
        raise ValueError("Exact capability inventory required")
    safe = {}
    for key, row in caps.items():
        if not isinstance(row, dict) or row.get("status") not in STATES:
            raise ValueError("Invalid observation")
        digest = row.get("evidence_sha256")
        if row["status"] != "unknown" and (not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest)):
            raise ValueError("Observed capability requires trace digest")
        safe[key] = {"status": row["status"], "evidence_sha256": digest if row["status"] != "unknown" else None}
    result = {"schema": 1, "host": record["host"], "install_route": record["install_route"], "capabilities": safe}
    for key in ("app_version", "model"):
        value = record.get(key, "unknown")
        if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9 ._+():-]{1,100}", value):
            raise ValueError("Invalid public host metadata")
        result[key] = value
    result["fingerprint_sha256"] = hashlib.sha256(json.dumps(result, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    result["host_acceptance"] = "not_established"
    return result

def template(host, install_route="unknown"):
    return {"host": host, "install_route": install_route, "capabilities":
            {k: {"status": "unknown"} for k in CAPABILITIES + EXTRA}}
