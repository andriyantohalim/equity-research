"""Recompute selected numerical/source checks and review structural report evidence.

Raw claims, source locators, issuer identifiers and exception text never leave this module.
"""
from pathlib import Path
from research import validate
from security_guard import read_json
from output_guard import ensure_safe_output
from research_quality_gate import quality
from acknowledgement_flow import gate
from scoped_report import scope_for
from visual_qa import pdf_pages
from debug_checks import timed,not_run

REVIEW_CODES=("snapshot_invalid","numeric_mismatch","listing_mismatch","reference_conflict",
              "coverage_gap","scope_blocked","source_evidence_partial","visual_smoke_failed","review_unavailable")

def inspect(config,source=None,directory=None,request=None,pending=None,reply=None,evidence=None,binding_status=None):
    if config["scope"]=="host_only":return [],[]
    checks=[];codes=[]
    if source is None:
        checks.append(not_run("quality"))
    else:
        def evaluate():
            d=read_json(source)
            if validate(d)["errors"]:return {"status":"fail","codes":["snapshot_invalid"]}
            ensure_safe_output(d,None)
            if config["scope"]=="report":
                if request is None or request.get("scope")!=scope_for(d,config["format"]):
                    return {"status":"fail","codes":["scope_blocked"]}
                try:
                    _,consent=gate(request,pending,reply)
                except (ValueError,KeyError,TypeError):
                    return {"status":"fail","codes":["scope_blocked"]}
                if consent["status"]!="permitted":return {"status":"fail","codes":["scope_blocked"]}
            else:
                mapping={"fundamentals":"fundamentals","technical":"technical","valuation":"conditional_valuation","financial-health":"financial_health","competitive":"competitive"}
                request_local={"features":[mapping[c] for c in config["commands"] if c in mapping]}
            q=quality(d,request if config["scope"]=="report" else request_local,evidence)
            findings=[]
            for k,code,status in (("numeric_consistency","numeric_mismatch","blocked"),("listing_reconciliation","listing_mismatch","blocked"),("primary_evidence","reference_conflict","conflicting")):
                if (q.get(k) or {}).get("status")==status:findings.append(code)
            if q["blockers"] or q["gaps"]:findings.append("coverage_gap")
            if (q.get("primary_evidence") or {}).get("status")!="structural_candidate":findings.append("source_evidence_partial")
            # Structural agreement is not an independent source review.
            return {"status":{"blocked":"fail","partial":"partial","structural_candidate":"pass"}[q["status"]],"codes":findings}
        row,result=timed("quality",evaluate,lambda v:v["status"])
        checks.append(row)
        codes.extend(result["codes"] if result is not None else ["review_unavailable"])
    if config["scope"]=="report" and config["format"]=="pdf":
        if directory is None or binding_status!="pass":checks.append(not_run("visual"))
        else:
            def raster():
                path=Path(directory)/"research.pdf"
                if path.is_symlink() or not path.is_file():raise ValueError("Unsafe PDF")
                pages=pdf_pages(path)
                if not pages:raise ValueError("Empty PDF")
                return len(pages)
            row,_=timed("visual",raster,lambda _:"partial") # raster is not a human layout review
            checks.append(row)
            if row["status"]=="fail":codes.append("visual_smoke_failed")
    return checks,sorted(set(codes))
