"""Validate calculated skill artifacts against the same immutable snapshot."""
from guardrail_engine import digest
from schema_validator import validate_contract
from math import isfinite

def finite_tree(x):
    if isinstance(x,dict):
        return all(finite_tree(v) for v in x.values())
    if isinstance(x,list):
        return all(finite_tree(v) for v in x)
    return not isinstance(x,float) or isfinite(x)

def result_status(data):
    if not data or isinstance(data,dict) and data.get("status")=="unavailable":
        return "unavailable"
    if isinstance(data,dict):
        return "partial"  # supplemental coverage is not equivalent to complete evidence
    if any(any(v is None for v in row.values()) for row in data):
        return "partial"
    return "pass"

def validate_result(snapshot, result):
    from regulatory_guard import check_tree
    check_tree(result)
    issues=validate_contract("common/skill-result.schema.json",result)
    if issues:
        raise ValueError("Skill output schema blocked: "+str(issues[0]))
    if not finite_tree(result):
        raise ValueError("Non-finite skill output")
    for key in ("security","as_of","price_basis"):
        if result[key]!=snapshot[key]:
            raise ValueError("Skill snapshot mismatch: "+key)
    if result["input_sha256"]!=digest(snapshot) or result["synthetic"]!=snapshot.get("synthetic",False):
        raise ValueError("Skill snapshot fingerprint mismatch")
    data=result["data"]
    if result["status"]!=result_status(data):
        raise ValueError("Skill status contradicts calculated data")
    skill=result["skill_id"]
    # Deterministic core results must reconcile exactly to the canonical snapshot.
    if skill in ("fundamentals","technical","valuation"):
        import research
        calculator=getattr(research,skill)
    else:
        from importlib import import_module
        modules={"valuation-metrics":"valuation_metrics","dividends":"dividend_metrics",
                 "financial-health":"financial_health","quantitative":"quantitative_report",
                 "competitive":"competitive_metrics","advanced-analysis":"advanced_analysis"}
        calculator=import_module(modules[skill]).calculate
    if data!=calculator(snapshot):
        raise ValueError("Skill output does not reconcile with canonical calculation")
    return result

def build_result(snapshot,skill,data,gate):
    result={"schema_version":2,"skill_id":skill,"input_sha256":digest(snapshot),
            "security":snapshot["security"],"as_of":snapshot["as_of"],
            "synthetic":snapshot.get("synthetic",False),"price_basis":snapshot["price_basis"],
            "status":result_status(data),"data":data,"warnings":gate["warnings"],"errors":[]}
    return validate_result(snapshot,result)
