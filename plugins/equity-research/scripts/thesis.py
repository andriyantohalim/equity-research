"""Public research assessment. No provisional or final investment ratings."""
import argparse
import hashlib
import json
import math
from copy import deepcopy
from datetime import date
from research import validate, valuation, read, write

DISCLAIMER = "This is AI-generated research content for informational and educational purposes, not financial or investment advice. It may contain errors, omissions or outdated information. Conditional valuations, forecasts and scenarios are model estimates, not predictions, guarantees or investment recommendations. Independently verify the information and conduct your own due diligence; consult a qualified financial professional where appropriate before making investment decisions. Research is performed on a best-effort basis using accessible public information and authorized connected data providers. Specialized datasets may be unavailable, incomplete, delayed or subject to discrepancies. Accuracy, completeness, consistency and timeliness are not guaranteed. Structural and numerical checks are not an independent audit. Missing evidence limits affected analyses; see the report-specific coverage and validation findings. Investments involve risk, including loss of capital. Historical performance does not guarantee future results."
REQUIRED = {"fundamental-analysis", "business-analysis", "technical-analysis", "equity-valuation", "equity-news-analysis", "equity-sentiment-analysis", "equity-risk-analysis", "equity-industry-analysis"}
from advanced_analysis import FEATURES as ADVANCED_FEATURES
OPTIONAL = {"macroeconomic-analysis", "equity-dividend-analysis", "equity-competitive-analysis", "equity-financial-health-analysis"} | {v[1] for v in ADVANCED_FEATURES.values()}

def fingerprint(d):
    snapshot = deepcopy(d)
    if isinstance(snapshot.get("investment_thesis"), dict):
        snapshot["investment_thesis"].pop("review", None)
    return hashlib.sha256(json.dumps(snapshot, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()

def nonempty(v):
    return isinstance(v, str) and bool(v.strip())

def evaluate(d):
    out = {"policy": "v1", "rating": "NO_RATING", "candidate": "NO_RATING", "status": "blocked", "research_status": "incomplete", "reasons": [], "disclaimer": DISCLAIMER, "horizon": "12_months", "scenarios": {}, "review_mode": None}
    errors = out["reasons"]
    try:
        out["fingerprint"] = fingerprint(d)
        gate = validate(d)
        if gate["errors"]:
            errors.extend(gate["errors"])
            return out
        out.update(security=d["security"], as_of=d["as_of"], synthetic=d.get("synthetic",False))
        t = d.get("investment_thesis")
        if not isinstance(t,dict):
            errors.append("Missing investment_thesis")
            return out
        known = {s["id"] for s in d["sources"]}
        def refs(v):
            return isinstance(v,list) and bool(v) and all(isinstance(x,str) and x in known for x in v)
        if t.get("horizon")!="12_months" or t.get("material_concerns_resolved") is not True:
            errors.append("Unsupported horizon or unresolved material concerns")
        coverage=t.get("coverage")
        if not isinstance(coverage,dict):
            coverage={}
        for k in sorted(REQUIRED):
            v=coverage.get(k)
            if not isinstance(v,dict) or v.get("status")!="pass" or not refs(v.get("source_ids")) or not nonempty(v.get("summary")):
                errors.append("Incomplete required evidence: "+k)
        v=coverage.get("macroeconomic-analysis")
        if not isinstance(v,dict) or v.get("status") not in ("pass","partial","blocked","not_material") or not nonempty(v.get("summary")) or (v.get("status")=="pass" and not refs(v.get("source_ids"))):
            errors.append("Missing macro coverage assessment")
        for key in d.get("advanced_analysis",{}):
            skill=ADVANCED_FEATURES[key][1]
            v=coverage.get(skill)
            if not isinstance(v,dict) or v.get("status") not in ("pass","partial","blocked","not_material") or not nonempty(v.get("summary")) or not refs(v.get("source_ids")):
                errors.append("Missing sourced coverage assessment: "+skill)
        if "competitive_analysis" in d:
            v=coverage.get("equity-competitive-analysis")
            if not isinstance(v,dict) or v.get("status") not in ("pass","partial","blocked","not_material") or not nonempty(v.get("summary")) or not refs(v.get("source_ids")):
                errors.append("Missing sourced competitive coverage assessment")
        if "financial_health" in d:
            v=coverage.get("equity-financial-health-analysis")
            if not isinstance(v,dict) or v.get("status") not in ("pass","partial","blocked","not_material") or not nonempty(v.get("summary")) or not refs(v.get("source_ids")):
                errors.append("Missing sourced financial health coverage assessment")
        if "dividend_analysis" in d:
            v=coverage.get("equity-dividend-analysis")
            if not isinstance(v,dict) or v.get("status") not in ("pass","partial","blocked","not_material") or not nonempty(v.get("summary")) or not refs(v.get("source_ids")):
                errors.append("Missing sourced dividend coverage assessment")
        for k in ("bullish_considerations","bearish_considerations"):
            rows=t.get(k)
            if not isinstance(rows,list) or not rows:
                errors.append("Missing "+k)
                continue
            for row in rows:
                if not isinstance(row,dict) or not nonempty(row.get("text")) or row.get("skill") not in REQUIRED|OPTIONAL or not refs(row.get("source_ids")):
                    errors.append("Invalid evidence in "+k)
        for k in ("thesis","counter_thesis","confidence_rationale"):
            if not nonempty(t.get(k)):
                errors.append("Missing "+k)
        for k in ("invalidation_conditions","catalysts","limitations"):
            rows=t.get(k)
            if not isinstance(rows,list) or any(not nonempty(x) for x in rows) or (k=="invalidation_conditions" and not rows):
                errors.append("Invalid "+k)
        ref=t.get("price_reference")
        prices=d["prices"]
        if d["price_basis"]!="raw" or not prices or not isinstance(ref,dict) or ref.get("latest_completed_session_verified") is not True or not refs(ref.get("source_ids")):
            errors.append("Verified raw latest completed session required")
        else:
            last=prices[-1]
            age=(date.fromisoformat(d["as_of"])-date.fromisoformat(last["date"])).days
            if ref.get("date")!=last["date"] or last["source_id"] not in ref["source_ids"] or not 0<=age<=4:
                errors.append("Price date, source or freshness mismatch")
            else:
                out.update(price=last["close"],price_date=last["date"])
        vals=valuation(d)
        scenarios={x["name"].strip().lower():x["per_share"] for x in vals}
        if len(vals)!=3 or set(scenarios)!={"bear","base","bull"} or not all(math.isfinite(x) and x>=0 for x in scenarios.values()) or not scenarios.get("bear",0)<=scenarios.get("base",0)<=scenarios.get("bull",0):
            errors.append("Require ordered nonnegative bear/base/bull DCF estimates")
        else:
            out["scenarios"]=scenarios
        if errors:
            return out
        gaps={k:v/out["price"]-1 for k,v in scenarios.items()}
        if not all(math.isfinite(x) for x in gaps.values()):
            errors.append("Nonfinite valuation gap")
            return out
        out["valuation_gaps"]=gaps
        # Conditional valuation gaps are useful research; never map them to an action.
        out["research_status"]="complete"
        errors.append("Distribution policy disables investment ratings")
        return out
    except (ValueError,TypeError,KeyError,OverflowError,AttributeError,ZeroDivisionError) as exc:
        errors.append("Invalid input: "+str(exc))
        return out

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",required=True)
    parser.add_argument("--out",required=True)
    a=parser.parse_args()
    try:
        from audit import reject_overwrite
        reject_overwrite(a.out,a.input)
        out=evaluate(read(a.input))
        write(a.out,out)
        return 2 if out["status"]=="blocked" else 0
    except (ValueError,OSError,TypeError) as exc:
        print("ERROR:",exc)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
