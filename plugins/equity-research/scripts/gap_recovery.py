"""Bounded evidence recovery, using only caller-bound authorized actions."""
from copy import deepcopy
from research_completion import assess
from guardrail_engine import digest
from security_guard import scan

def recover(snapshot,actions,*,max_rounds=2):
    if type(max_rounds) is not int or not 0<=max_rounds<=3:
        raise ValueError("Recovery budget outside supported interval")
    if not isinstance(actions,dict) or any(not callable(v) for v in actions.values()):
        raise ValueError("Trusted section recovery callbacks required")
    current=deepcopy(snapshot);history=[];attempted=set()
    for _ in range(max_rounds):
        status=assess(current)
        gaps=set(status["essential_gaps"])
        eligible=sorted(gaps&actions.keys()-attempted)
        if not eligible:break
        for key in eligible:
            attempted.add(key)
            before=digest(current)
            candidate=actions[key](deepcopy(current))
            if candidate is None:
                history.append({"section":key,"outcome":"unavailable","before":before});continue
            if scan(candidate) or any(candidate[k]!=current[k] for k in ("security","as_of","price_basis")) or candidate.get("synthetic",False)!=current.get("synthetic",False):
                raise ValueError("Incompatible or unsafe recovery")
            after=assess(candidate)
            # Never accept losing already established essential coverage.
            if not set(after["essential_gaps"])<=set(assess(current)["essential_gaps"]):
                raise ValueError("Recovery regressed essential coverage")
            current=deepcopy(candidate)
            history.append({"section":key,"outcome":"unchanged" if digest(current)==before else "updated","before":before,"after":digest(current)})
    return current,{"snapshot_sha256":digest(current),"attempts":history,"completion":assess(current),
                    "scope":"Caller-bound local recovery only; no automatic permission or provider discovery."}
