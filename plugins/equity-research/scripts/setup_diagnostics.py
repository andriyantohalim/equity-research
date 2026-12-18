"""Read-only setup diagnostics. Never mutate installation or infer activation."""
import argparse
import json
from pathlib import Path
from host_fingerprint import fingerprint
from installed_identity import identify
from plugin_compatibility import check

ROOT = Path(__file__).resolve().parents[1]

def diagnose(observation, root=ROOT, *, expected_version=None, expected_digest=None):
    host = fingerprint(observation)
    caps = host["capabilities"]
    issues = []
    identity = None
    try:
        identity = identify(root, expected_digest)
        check(root)
    except (OSError, ValueError, KeyError, TypeError):
        issues.append("invalid_or_incomplete_package")
    if identity and expected_version is not None and identity["version"] != expected_version:
        issues.append("installed_version_mismatch")
    for key in ("package_discovery", "skill_loading", "policy_loading"):
        if caps[key]["status"] != "available":
            issues.append(key+"_not_observed")
    if caps["python_execution"]["status"] != "available" and caps["remote_mcp"]["status"] != "available":
        issues.append("executor_not_observed")
    status = "blocked" if issues else "activation_candidate"
    return {"status": status, "package": identity, "host": host, "issues": issues,
            "next_action": "verify_actual_installed_source_and_fresh_host_session" if issues else "run_activation_challenge",
            "automatic_reinstall": False, "host_acceptance": "not_established"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--observations", required=True)
    parser.add_argument("--expected-version")
    parser.add_argument("--expected-digest")
    args = parser.parse_args()
    try:
        result = diagnose(json.loads(Path(args.observations).read_text(encoding="utf-8")),
                          expected_version=args.expected_version, expected_digest=args.expected_digest)
        print(json.dumps(result))
        return 0 if result["status"] != "blocked" else 2
    except (OSError, ValueError, KeyError, TypeError):
        print(json.dumps({"status": "blocked", "host_acceptance": "not_established"}))
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
