"""Verify a detached independent-review signature; never sign or access a private key."""
import base64
import datetime as dt
import os
import hashlib
import hmac
import re
import stat
from pathlib import Path
from guardrail_engine import canonical,digest

KEY_ENV="EQUITY_RESEARCH_REVIEW_PUBLIC_KEY"
PIN_ENV="EQUITY_RESEARCH_REVIEW_PUBLIC_KEY_SHA256"
FIELDS={"version","reviewer_id","review_run_id","reviewed_at","snapshot_sha256","ledger_sha256","policy_sha256",
        "checked_source_ids","unresolved_material_issues","observed_execution","host_permissions_verified","signature"}

def unsigned_ledger(ledger):
    return {k:v for k,v in ledger.items() if k!="review_attestation"}

def payload(d,ledger,policy,reviewer_id,review_run_id,reviewed_at):
    """Construct a payload for an external reviewer to examine, amend if necessary, and sign."""
    return {"version":1,"reviewer_id":reviewer_id,"review_run_id":review_run_id,"reviewed_at":reviewed_at,
            "snapshot_sha256":digest(d),"ledger_sha256":digest(unsigned_ledger(ledger)),"policy_sha256":digest(policy),
            "checked_source_ids":sorted(s["id"] for s in d["sources"]),"unresolved_material_issues":[],
            "observed_execution":True,"host_permissions_verified":True}

def public_key():
    from cryptography.hazmat.primitives.serialization import load_pem_public_key,Encoding,PublicFormat
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    path=os.environ.get(KEY_ENV)
    pin=os.environ.get(PIN_ENV,"")
    if not path or not re.fullmatch(r"[0-9a-f]{64}",pin):
        raise ValueError("Trusted review public key and out-of-band fingerprint required")
    source=Path(path)
    if not source.is_absolute() or source.is_symlink() or not source.is_file():raise ValueError("Trusted absolute regular key file required")
    flags=os.O_RDONLY | getattr(os,"O_NOFOLLOW",0) | getattr(os,"O_NONBLOCK",0)
    with os.fdopen(os.open(source,flags),"rb") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):raise ValueError("Regular key file required")
        raw=f.read(16385)
    if len(raw)>16384:
        raise ValueError("Public key too large")
    key=load_pem_public_key(raw)
    if not isinstance(key,Ed25519PublicKey):
        raise ValueError("Expected trusted Ed25519 public key")
    fingerprint=hashlib.sha256(key.public_bytes(Encoding.Raw,PublicFormat.Raw)).hexdigest()
    if not hmac.compare_digest(fingerprint,pin):raise ValueError("Review trust anchor fingerprint mismatch")
    return key

def nonempty(x):
    return isinstance(x,str) and bool(x.strip())

def review_guard(d,ledger,policy):
    if not isinstance(ledger,dict) or not isinstance(ledger.get("review_attestation"),dict):
        return ["Trusted independent review attestation missing"]
    att=ledger["review_attestation"]
    review=(d.get("investment_thesis") or {}).get("review",{})
    if not isinstance(review,dict) or review.get("mode")!="independent" or review.get("status")!="PASS":
        return ["Only independently reviewed PASS may authorize publication"]
    if set(att)!=FIELDS or att.get("version")!=1:
        return ["Malformed trusted review attestation"]
    execution=ledger.get("execution")
    if not isinstance(execution,dict) or not nonempty(execution.get("researcher_id")) or not nonempty(execution.get("research_run_id")) or execution.get("tool_scope")!="research_read_only":
        return ["Trusted execution record missing"]
    if not nonempty(att.get("reviewer_id")) or not nonempty(att.get("review_run_id")) or att["reviewer_id"]==execution["researcher_id"] or att["review_run_id"]==execution["research_run_id"]:
        return ["Reviewer and research run must be independent"]
    try:
        stamp=dt.datetime.fromisoformat(att["reviewed_at"].replace("Z","+00:00"))
        if stamp.tzinfo is None or stamp>dt.datetime.now(dt.timezone.utc) or any(stamp<dt.datetime.fromisoformat(s["retrieved_at"].replace("Z","+00:00")) for s in d["sources"]):
            return ["Review timestamp inconsistent with source retrieval"]
    except (TypeError,ValueError,AttributeError,KeyError):
        return ["Review timestamp invalid"]
    expected=payload(d,ledger,policy,att["reviewer_id"],att["review_run_id"],att["reviewed_at"])
    message={k:v for k,v in att.items() if k!="signature"}
    if message!=expected:
        return ["Review attestation does not bind snapshot, evidence, policy and resolved concerns"]
    try:
        signature=base64.b64decode(att["signature"],validate=True)
        public_key().verify(signature,canonical(message))
    except Exception:
        return ["Trusted independent review signature unavailable or invalid"]
    return []
