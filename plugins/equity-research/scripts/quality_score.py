"""Transparent policy-check completion score, never an authorization decision."""
GROUPS={"source":("source",),"data":("data","input","workflow","report"),"freshness":("freshness",),
        "valuation":("valuation",),"review":("review","security")}

def quality_score(result,policy):
    weights=policy["quality"]["weights"]
    if set(weights)!=set(GROUPS) or any(type(v) is not int or v<=0 for v in weights.values()) or sum(weights.values())!=100:
        raise ValueError("Invalid quality weights")
    checks={x["id"]:x["status"] for x in result["checks"]}
    dims={}
    for group,ids in GROUPS.items():
        count=sum(checks.get(x)=="pass" for x in ids)
        dims[group]={"passed":count,"required":len(ids),"points":round(weights[group]*count/len(ids),2)}
    return {"score":round(sum(x["points"] for x in dims.values())),
            "dimensions":dims,"interpretation":"Heuristic policy-check completion only; not factual accuracy, financial confidence or return probability",
            "may_override_blocker":False}
