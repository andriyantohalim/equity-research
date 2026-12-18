"""Measurable exhibit acceptance; subjective research quality requires independent review."""
from market_coverage import coverage

RUBRIC={"accuracy_and_evidence":30,"research_completeness":20,
        "analytical_usefulness":20,"visualization_quality":15,"readability":10,"reproducibility":5}

def assess(snapshot,model,exports,errors):
    market=coverage(snapshot)
    checks=[]
    for report in exports:
        if report["format"] not in ("pdf","html"):continue
        selected=set(report.get("exhibits",{}).get("selected",[]))
        if market["sessions"]:
            checks.append({"format":report["format"],"check":"historical_candlesticks",
                           "status":"pass" if selected & {"price-recent.png","price-technical.png"} else "fail"})
        else:
            checks.append({"format":report["format"],"check":"historical_candlesticks","status":"unavailable"})
        if market["sessions"]>=21:
            checks.append({"format":report["format"],"check":"historical_return_distribution",
                           "status":"pass" if "price-return-distribution.png" in selected else "fail"})
    failed=any(c["status"]=="fail" for c in checks)
    return {"version":1,"status":"blocked" if errors or failed else "independent_review_required",
            "profile":model.get("reader_profile"),"market_coverage":market,"checks":checks,
            "rubric_weights":RUBRIC,"target_score":85,"score":None,
            "independent_review_required":["financial accuracy and source truth","analytical relevance",
                                           "visual readability","company-specific insights"],
            "limitations":"Automated chart coverage is not evidence of financial accuracy, source freshness or investment merit."}
