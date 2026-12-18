"""Data-access preference is separate from structural and publication gates."""
MODES=("best_effort","connected_provider","verified")
STATES=("verified","observed","missing","conflicting","unverified","blocked","not_applicable")
def assess_mode(mode,required,observations):
    if mode not in MODES or not isinstance(required,list) or not required or len(set(required))!=len(required):
        raise ValueError("Explicit mode and unique scope required")
    if not isinstance(observations,dict) or set(observations)-set(required):
        raise ValueError("Unexpected observations")
    rows={}
    for key in required:
        row=observations.get(key,{"state":"missing","evidence":None})
        if set(row)!={"state","evidence"} or row["state"] not in STATES:
            raise ValueError("Invalid evidence state")
        if row["state"] in ("verified","observed","not_applicable") and not (isinstance(row["evidence"],str) and row["evidence"].strip()):
            raise ValueError("Evidence required for claimed coverage")
        rows[key]=row["state"]
    gaps=[k for k,v in rows.items() if v not in ("verified","not_applicable")]
    return {"mode":mode,"datasets":rows,"gaps":gaps,
            "status":"blocked" if mode=="verified" and gaps else "limited" if gaps else "verification_candidate",
            "rating":"NO_RATING","publication_approval":False,
            "disclosure":"Best-effort accessible evidence; accuracy, completeness and timeliness are not guaranteed. Material gaps restrict affected analysis."}
