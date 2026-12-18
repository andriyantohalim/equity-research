"""Weighted editorial qualification; independent judgments are recorded, not generated."""
import argparse
from fractions import Fraction
from pathlib import Path
from research import read,write
from report_usefulness import RUBRIC
from report_inspection import inspect

THRESHOLD=85
CRITICAL=("material_facts_reconciled","calculations_and_chart_values_verified",
          "all_material_claims_traceable","research_only_policy_verified",
          "no_material_layout_or_cross_format_defects")
FIELDS=("snapshot_sha256","audit_sha256","synthetic","formats")

def template(inspection):
    if inspection["status"]!="structural_pass":
        raise ValueError("Passing structural inspection required")
    return {"version":1,**{k:inspection[k] for k in FIELDS},
            "reviewer":None,"review_mode":None,"independence_attested":False,
            "dimensions":{k:{"score":None,"evidence":""} for k in RUBRIC},
            "critical":{k:{"status":"unreviewed","evidence":""} for k in CRITICAL}}

def evaluate(inspection,record):
    expected=template(inspection)
    if type(record.get("version")) is not int or record["version"]!=1 or any(record.get(k)!=expected[k] for k in FIELDS):
        raise ValueError("Review does not match current inspected artifacts")
    if set(record.get("dimensions",{}))!=set(RUBRIC) or set(record.get("critical",{}))!=set(CRITICAL):
        raise ValueError("Review rubric differs from required dimensions")
    def evidence(row):
        return isinstance(row.get("evidence"),str) and bool(row["evidence"].strip())
    reviewer=record.get("reviewer")
    independent=(isinstance(reviewer,str) and bool(reviewer.strip()) and
                 record.get("review_mode")=="human" and record.get("independence_attested") is True)
    blocked=[]
    if not independent:blocked.append("Independent human review not recorded")
    total=Fraction(0);complete=True
    for k,w in RUBRIC.items():
        row=record["dimensions"][k];n=row.get("score")
        if type(n) is not int or not 0<=n<=5 or not evidence(row):
            blocked.append("Missing or invalid dimension: "+k);complete=False
        else:total+=Fraction(w*n,5)
    for k in CRITICAL:
        row=record["critical"][k]
        if row.get("status")!="pass" or not evidence(row):
            blocked.append("Critical check not passed: "+k)
    score=float(total) if complete and independent else None
    if score is not None and score<THRESHOLD:blocked.append("Score below threshold")
    if inspection["synthetic"]:blocked.append("Synthetic artifact cannot qualify live research")
    return {"version":1,**{k:inspection[k] for k in FIELDS},
            "status":"pass" if not blocked else "blocked",
            "score":score,"threshold":THRESHOLD,"weights":RUBRIC,"blocked":blocked,
            "scope":"Recorded independent human judgments only. Reviewer identity and evidence truth are not authenticated; this is not release or regulatory approval."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("input","directory","out"):p.add_argument("--"+k,required=True)
    p.add_argument("--review")
    a=p.parse_args()
    try:
        target=Path(a.out).resolve()
        if target.exists() or target.is_relative_to(Path(a.directory).resolve()):
            raise ValueError("Use a new external output")
        inspection=inspect(read(a.input),a.directory)
        result=evaluate(inspection,read(a.review)) if a.review else template(inspection)
        write(target,result)
        return 2 if result.get("status")=="blocked" else 0
    except (ValueError,KeyError,TypeError,OSError,ImportError,AttributeError):return 2

if __name__=="__main__":raise SystemExit(main())
