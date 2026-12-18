"""Convert known operational blockers to concise, safe user-facing recovery guidance."""
import argparse
import json

ACTIONS={
    "plugin_not_loaded":("Plugin invocation was not observed.","Select the installed plugin in a fresh supported session and verify the smoke-test invocation.","retry_after_setup"),
    "runtime_incomplete":("Local calculations or exports are unavailable.","Use an approved runtime or request a factual brief without unverified calculations.","narrow_scope"),
    "policy_unavailable":("Required research policy could not be loaded.","Restore the official package before affected research.","stop"),
    "access_denied":("The requested data source is not accessible.","Use an authorized alternative or supply permitted evidence; do not retry denied access.","narrow_scope"),
    "missing_data":("Essential evidence is missing.","Obtain the missing observations or deliver only supported findings.","narrow_scope"),
    "conflicting_data":("Available observations disagree.","Reconcile identity, period, units and original sources before using the values.","stop"),
    "invalid_snapshot":("Research inputs failed structural validation.","Correct the canonical inputs and rerun validation before analysis.","stop"),
    "acknowledgement_required":("Advanced research needs the current request acknowledgement.","Offer standard research or follow the exact request-bound acknowledgement process.","await_user"),
    "render_failed":("The requested report was not verified.","Use a fresh output directory and verify the generated artifacts; do not deliver unverified files.","retry_after_setup"),
    "review_unavailable":("Independent evidence review is not established.","Label review limitations and provide only supported general research.","narrow_scope"),
    "unknown":("The requested operation could not be verified.","Stop the affected operation and inspect local diagnostics; do not guess the cause.","stop"),
}

def recovery(codes):
    if not isinstance(codes,list) or not codes or any(not isinstance(k,str) or k not in ACTIONS for k in codes):
        raise ValueError("Use known operational blocker codes only")
    rows=[]
    for code in dict.fromkeys(codes):
        message,action,mode=ACTIONS[code]
        rows.append({"code":code,"message":message,"next_action":action,"mode":mode})
    priority=("stop","await_user","retry_after_setup","narrow_scope")
    return {"version":1,"status":"blocked","mode":next(k for k in priority if any(x["mode"]==k for x in rows)),
            "blockers":rows,"rating":"NO_RATING","scope":"Guidance only; no retry, permission grant, source verification or artifact delivery."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("codes",nargs="+",choices=ACTIONS)
    a=p.parse_args()
    print(json.dumps(recovery(a.codes),indent=2))
    return 2
if __name__=="__main__":raise SystemExit(main())
