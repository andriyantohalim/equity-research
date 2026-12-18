"""Research evidence gate; distributed research never issues a rating."""
from guardrail_engine import run_checks, load_policy, ratings_enabled
from quality_score import quality_score
from source_guard import source_guard
from data_guard import completeness_guard, freshness_guard
from security_guard import input_guard, injection_guard
from valuation_guard import valuation_guard
from review_guard import review_guard
from workflow import check
from thesis import DISCLAIMER
from research import validate, valuation
from valuation_metrics import calculate

def workflow_guard(d, ledger, policy):
    if not isinstance(ledger, dict):
        return ["Full-research workflow ledger not supplied"]
    return check(d, ledger)["issues"]

def report_guard(d, ledger, policy):
    from report_model import DETAIL, section_id, coverage_line, validate_report_inputs
    gate=validate(d)
    if gate["errors"]:
        return gate["errors"]
    issues=validate_report_inputs(d)
    t=dict(d.get("investment_thesis") or {})
    t["_known_sources"]={s["id"] for s in d["sources"]}
    if not d.get("executive_summary"):
        issues.append("No sourced overall synthesis supplied")
    ids={section_id(s) for s in d.get("sections",[]) if s.get("claims")}
    for key,title,skill in DETAIL:
        # Preserve required research coverage; new dividend payloads require reviewed narrative and coverage.
        if key.startswith("advanced_") and key[len("advanced_"):] not in d.get("advanced_analysis",{}):
            continue
        if key=="corporate_events" and "corporate_events" not in d and key not in ids:
            continue
        if key=="corporate_events" and d.get("corporate_events",{}).get("coverage") != "complete":
            issues.append("Corporate event evidence coverage incomplete")
        if key=="competitive" and "competitive_analysis" not in d:
            continue
        if key=="dividend" and "dividend_analysis" not in d:
            continue
        if key=="financial_health" and "financial_health" not in d:
            continue
        if key!="macro" and key not in ids:
            issues.append("Missing detailed "+title)
        if skill and key!="macro" and not coverage_line(t,skill):
            issues.append("Missing coverage summary for "+title)
    if any(x["sector"] in ("bank","reit") for x in d.get("advanced_analysis",{}).values()):
        issues.append("Sector-specific diagnostics do not authorize operating-company FCFF publication")
    if not valuation(d):
        issues.append("DCF scenarios unavailable")
    market=calculate(d)
    if market["status"]=="unavailable":
        issues.append("Observed market valuation inputs unavailable")
    elif market["market"].get("enterprise_value") is None:
        issues.append("Observed market EV bridge incomplete")
    return issues

def distribution_guard(d,ledger,policy):
    return [] if ratings_enabled(policy) else ["Distribution policy disables investment ratings"]

def authorize(d, ledger=None):
    result=run_checks(d,ledger,[("distribution",distribution_guard),("workflow",workflow_guard),("report",report_guard),("source",source_guard),("data",completeness_guard),("freshness",freshness_guard),("input",input_guard),("security",injection_guard),("valuation",valuation_guard),("review",review_guard)])
    issues=list(dict.fromkeys(i for c in result["checks"] for i in c["issues"]))
    rating="NO_RATING"
    if result["status"]=="ready":
        result["status"]="blocked"
        issues.append("Research-only distribution never authorizes ratings")
    try:
        quality=quality_score(result,load_policy())
    except (ValueError,TypeError,KeyError,OSError):
        quality={"score":None,"dimensions":{},"interpretation":"Quality score unavailable"}
    research_checks=[c for c in result["checks"] if c["id"]!="distribution"]
    expected={"workflow","report","source","data","freshness","input","security","valuation","review"}
    complete={c["id"] for c in research_checks}==expected and all(c["status"]=="pass" for c in research_checks)
    return {**result,"rating":rating,"issues":issues,"quality":quality,"disclaimer":DISCLAIMER,
            "research_status":"complete" if complete else "incomplete",
            "evidence_review":"reviewed" if any(c["id"]=="review" and c["status"]=="pass" for c in research_checks) else "unverified"}
