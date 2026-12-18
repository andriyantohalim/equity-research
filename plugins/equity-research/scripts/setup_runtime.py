"""Read-only discovery by default; no remote MCP endpoint exists in this release."""
import argparse
import json
from pathlib import Path
from setup_diagnostics import diagnose
from setup_readiness import readiness
from setup_state import initial, load, save, transition

def select_mode(observation, *, state_root=None, runtime_root=None, exports=False, candidates=(), bootstrap_call=None):
    diag = diagnose(observation)
    caps = diag["host"]["capabilities"]
    if diag["status"] != "activation_candidate":
        return {"status": "blocked", "mode": "none", "diagnostics": diag, "next_action": "offer_setup"}
    ident = diag["package"]["content_sha256"]
    host = diag["host"]["fingerprint_sha256"]
    prior = load(state_root, ident, host) if state_root is not None else initial(ident, host)
    row = transition(initial(ident, host), "discovering")
    result = {"diagnostics": diag, "previous_state": prior["state"],
              "remote": "not_implemented", "host_acceptance": "not_established"}
    if caps["python_execution"]["status"] != "available":
        row = transition(row, "limited")
        result.update(status="limited", mode="factual_only", next_action="configure_supported_executor")
    else:
        if bootstrap_call is None:
            from runtime_bootstrap import bootstrap as bootstrap_call, candidates as discover, default_state_root
            candidates = discover(candidates)
            runtime_root = runtime_root or default_state_root()
        _, _, receipt = bootstrap_call(candidates, state_root=runtime_root, exports=exports, approved=False)
        decision = readiness(diag, receipt, exports=exports)
        result["bootstrap"] = receipt
        result.update(decision)
        if decision["status"] == "ready":
            row = transition(transition(row, "qualifying"), "ready")
            result["mode"] = "local"
        elif decision["next_action"] == "request_install_approval":
            row = transition(row, "awaiting_approval")
            result["mode"] = "factual_only"
        else:
            row = transition(row, "limited")
            result["mode"] = "factual_only"
    # Writes are only to an explicitly chosen external state directory. Never store raw host traces.
    if state_root is not None:
        save(state_root, row)
    result["setup_state"] = row["state"]
    return result

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--observations", required=True)
    parser.add_argument("--state-root", help="Explicit external directory for persistent setup status")
    parser.add_argument("--runtime-root", help="Dedicated external runtime state directory")
    parser.add_argument("--candidate", action="append", default=[])
    parser.add_argument("--exports", action="store_true")
    args = parser.parse_args(argv)
    try:
        observations = json.loads(Path(args.observations).read_text(encoding="utf-8"))
        result = select_mode(observations, state_root=args.state_root, runtime_root=args.runtime_root,
                             exports=args.exports, candidates=args.candidate)
        print(json.dumps(result, indent=2))
        return 0 if result["status"] == "ready" else 2
    except (OSError, ValueError, TypeError, KeyError):
        print(json.dumps({"status": "blocked", "mode": "none", "host_acceptance": "not_established"}))
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
