"""Actual local synthetic execution, not proof of host skill invocation."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from installed_identity import identify

ROOT = Path(__file__).resolve().parents[1]

def challenge(nonce, *, qualify=None):
    if not isinstance(nonce, str) or not re.fullmatch(r"[a-f0-9]{32,128}", nonce):
        raise ValueError("Use a fresh hexadecimal challenge")
    identity = identify(ROOT)
    if qualify is None:
        from runtime_qualification import qualify
    result = qualify()
    digest = result.get("fundamentals_sha256")
    passed = (result.get("core_qualified") is True and result.get("execution", {}).get("fundamentals") == "pass"
              and isinstance(digest, str) and re.fullmatch(r"[a-f0-9]{64}", digest) is not None)
    receipt = {"nonce": nonce, "package": identity, "status": "qualified" if passed else "blocked",
               "synthetic_sha256": digest if passed else None, "host_acceptance": "not_established",
               "scope": "Local unsigned execution evidence; retain original host trace separately."}
    receipt["receipt_sha256"] = hashlib.sha256(json.dumps(receipt, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return receipt

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--nonce", required=True)
    args = parser.parse_args()
    try:
        result = challenge(args.nonce)
        print(json.dumps(result))
        return 0 if result["status"] == "qualified" else 2
    except (OSError, ValueError, KeyError, TypeError):
        print(json.dumps({"status": "blocked", "host_acceptance": "not_established"}))
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
