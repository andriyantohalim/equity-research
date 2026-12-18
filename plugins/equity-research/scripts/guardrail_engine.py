"""Fail-closed, deterministic guardrail primitives. Not a host sandbox."""
import hashlib
import json
from pathlib import Path

POLICY_PATH = Path(__file__).resolve().parents[1] / "policies" / "guardrails.json"

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")

def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()

def load_policy():
    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    if policy["version"] != 1 or policy["execution"]["fail_closed"] is not True or policy["execution"]["allow_trade_execution"] is not False or policy["publication"]["fallback_rating"] != "NO_RATING" or policy["publication"]["require_independent_review"] is not True:
        raise ValueError("Unsupported or unsafe guardrail policy")
    if policy["publication"].get("distribution") != "public_research_only":
        raise ValueError("Missing or unsupported distribution policy")
    return policy

def ratings_enabled(policy):
    # The distributed runtime has no rating capability, even with an altered policy.
    return False

def run_checks(snapshot, ledger, checks):
    """Every registered check is mandatory; exceptions are blockers, not passes."""
    results = []
    try:
        policy = load_policy()
        policy_hash = digest(policy)
    except (OSError, ValueError, TypeError, KeyError):
        return {"status":"blocked","policy_hash":None,"checks":[{"id":"policy","status":"blocked","issues":["Policy unavailable or invalid"]}]}
    for name, fn in checks:
        try:
            issues = fn(snapshot, ledger, policy)
            if not isinstance(issues, list) or any(not isinstance(x, str) or not x for x in issues):
                raise ValueError("Malformed check result")
        except Exception:
            issues = ["Guardrail could not complete: " + name]
        results.append({"id":name,"status":"blocked" if issues else "pass","issues":issues})
    if not results or len({x["id"] for x in results}) != len(results):
        results.append({"id":"registry","status":"blocked","issues":["Missing or duplicate guardrail registration"]})
    return {"status":"ready" if all(x["status"]=="pass" for x in results) else "blocked",
            "policy_hash":policy_hash,"checks":results}
