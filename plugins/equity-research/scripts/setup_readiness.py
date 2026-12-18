"""Pure readiness routing; cannot grant access, provision or certify a host."""

def readiness(diagnostics, bootstrap=None, *, analytical=True, exports=False):
    if not isinstance(diagnostics, dict) or diagnostics.get("status") != "activation_candidate":
        return {"status": "blocked", "next_action": "offer_setup", "analytics": False, "exports": False}
    if not analytical and not exports:
        return {"status": "limited", "next_action": "bounded_factual_lookup", "analytics": False, "exports": False}
    bootstrap = bootstrap or {}
    if bootstrap.get("status") == "ready":
        attempts = bootstrap.get("attempts", [])
        probes = [row.get(key, {}) for row in attempts for key in ("qualification", "managed_qualification")]
        probes.append(bootstrap.get("post_install_qualification", {}))
        valid = any(p.get("status") == "ready" and p.get("exit_code") == 0 and p.get("fundamentals") == "pass"
                    and (not exports or p.get("exports") == "pass") for p in probes)
        if valid:
            return {"status": "ready", "next_action": "continue_existing_research_gates",
                    "analytics": True, "exports": exports}
    action = "request_install_approval" if bootstrap.get("recovery") == "approval_required" else "offer_setup"
    return {"status": "limited", "next_action": action, "analytics": False, "exports": False}
