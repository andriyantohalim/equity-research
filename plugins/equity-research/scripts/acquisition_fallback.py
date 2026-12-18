"""Ordered authorized acquisition adapters; do not hide integrity failures."""
from availability import record

class ProviderUnavailable(ValueError):
    def __init__(self,outcome,reason):
        if outcome not in {"missing","access_denied","subscription_required","rate_limited","provider_error","stale","conflicting","unverified"}:
            raise ValueError("Invalid acquisition outcome")
        super().__init__(reason)
        self.outcome=outcome

def acquire(providers):
    attempts=[]
    for name,fetch in providers:
        try:
            value=fetch()
            if value is None:
                raise ProviderUnavailable("missing","No supported observations")
        except ProviderUnavailable as exc:
            attempts.append({"provider":name,"outcome":exc.outcome})
            if exc.outcome=="conflicting":
                return None,record("conflicting","Reconcile conflicting evidence before fallback",attempts)
            continue
        attempts.append({"provider":name,"outcome":"success"})
        return value,record("available",attempts=attempts)
    outcomes={x["outcome"] for x in attempts}
    status=next(iter(outcomes)) if len(outcomes)==1 else "missing"
    if status=="rate_limited":
        status="provider_error"
    return None,record(status,"No eligible authorized provider returned data",attempts)

def recovery_plan(dataset, inventory, attempts, *, allowed_ids=None):
    """Rank permitted untried alternatives; never infer or replay an attempt.

    A conflicting response requires reconciliation before data can be used.
    Transient same-provider retries are owned by the adapter's bounded policy.
    """
    from data_provider import plan
    outcomes={"success","missing","access_denied","subscription_required","rate_limited",
              "provider_error","stale","conflicting","unverified"}
    if not isinstance(attempts,list) or any(not isinstance(a,dict) or
            set(a)!={"provider","outcome"} or not isinstance(a["provider"],str) or
            not a["provider"].strip() or not isinstance(a["outcome"],str) or
            a["outcome"] not in outcomes for a in attempts):
        raise ValueError("Invalid observed attempts")
    attempted={a["provider"] for a in attempts}
    remaining=[i for i in plan(dataset,inventory,allowed_ids=allowed_ids)["candidate_ids"]
               if i not in attempted]
    observed={a["outcome"] for a in attempts}
    if "conflicting" in observed:
        action="reconcile_conflicting_evidence"
    elif "success" in observed:
        action="validate_observed_data"
        remaining=[]
    elif remaining:
        action="try_authorized_alternative"
    elif not attempts:
        action="no_eligible_provider"
    elif "stale" in observed:
        action="request_newer_observation"
    elif "access_denied" in observed or "subscription_required" in observed:
        action="request_permitted_alternative_or_mark_unavailable"
    elif "unverified" in observed:
        action="request_independent_evidence"
    elif "missing" in observed:
        action="targeted_search_or_mark_unavailable"
    else:
        action="report_provider_failure"
    return {"dataset":dataset,"next_action":action,"candidate_ids":remaining,
            "attempts":[dict(a) for a in attempts],"executed":False}
