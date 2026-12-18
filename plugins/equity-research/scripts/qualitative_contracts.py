"""Source-linked qualitative handoffs from one canonical snapshot."""
from guardrail_engine import digest
from schema_validator import validate_contract

SKILLS={"equity-corporate-event-analysis":"corporate_events","business-analysis":"business","equity-industry-analysis":"industry","equity-news-analysis":"news","equity-sentiment-analysis":"sentiment","macroeconomic-analysis":"macro","equity-risk-analysis":"risk"}

def build_result(snapshot,skill):
    from report_model import section_id
    if skill not in SKILLS:
        raise ValueError("Unsupported qualitative skill")
    claims=[claim for section in snapshot.get("sections",[]) if section_id(section)==SKILLS[skill] for claim in section["claims"]]
    thesis=snapshot.get("investment_thesis") or {}
    coverage=thesis.get("coverage",{}).get(skill,{})
    known={s["id"] for s in snapshot["sources"]}
    source_ids=sorted({sid for claim in claims for sid in claim["source_ids"]})
    limitations=[]
    coverage_ids=coverage.get("source_ids",[])
    status=coverage.get("status")
    if not claims:
        status="blocked" if status=="blocked" else "not_material" if status=="not_material" and coverage.get("summary") and coverage_ids else "unavailable"
        limitations.append("No canonical findings supplied")
    elif status not in ("pass","partial","blocked","not_material"):
        status="partial"
        limitations.append("No explicit coverage decision")
    if status=="pass" and (not source_ids or not coverage_ids or not coverage.get("summary")):
        status="partial"
        limitations.append("Coverage or evidence incomplete")
    if coverage.get("summary") and status!="pass":
        limitations.append(coverage["summary"])
    source_ids=sorted(set(source_ids+coverage_ids))
    if not set(source_ids)<=known:
        raise ValueError("Unknown qualitative evidence source")
    result={"schema_version":2,"skill_id":skill,"status":status,
            "input_sha256":digest(snapshot),"security":snapshot["security"],
            "as_of":snapshot["as_of"],"synthetic":snapshot.get("synthetic",False),
            "data":claims,"source_ids":source_ids,"limitations":limitations,
            "warnings":[],"errors":["Canonical coverage blocked"] if status=="blocked" else []}
    from regulatory_guard import check_tree
    check_tree(result)
    issues=validate_contract("common/qualitative-result.schema.json",result)
    if issues:
        raise ValueError("Qualitative contract blocked: "+str(issues[0]))
    return result

def validate_result(snapshot,result):
    issues=validate_contract("common/qualitative-result.schema.json",result)
    if issues or result!=build_result(snapshot,result["skill_id"]):
        raise ValueError("Qualitative output does not reconcile with canonical snapshot")
    return result

def main():
    import argparse
    from research import read,write,validate
    from audit import reject_overwrite
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",required=True)
    p.add_argument("--skill",required=True,choices=sorted(SKILLS))
    p.add_argument("--out",required=True)
    a=p.parse_args()
    try:
        reject_overwrite(a.out,a.input)
        d=read(a.input)
        if d.get("schema_version")!=2 or validate(d)["errors"]:
            raise ValueError("Validated v2 snapshot required")
        write(a.out,build_result(d,a.skill))
        return 0
    except (ValueError,TypeError,KeyError,OSError) as exc:
        print("Qualitative contract blocked:",exc)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
