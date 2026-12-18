"""Local full-research workflow ledger and readiness check, not an LLM runner."""
import argparse
import json
from research import read, write, validate
from thesis import fingerprint, evaluate

# Macro is optional with documented limitation; all other stages required for complete research.
STAGES={
    "identity":(),
    "acquisition":("identity",),
    "validation":("acquisition",),
    "fundamental":("validation",),
    "business":("validation",),
    "industry":("fundamental","business"),
    "technical":("validation",),
    "news":("validation",),
    "sentiment":("validation",),
    "macro":("validation",),
    "risk":("fundamental","business","news","industry"),
    "valuation":("fundamental","business","industry","risk"),
    "thesis":("fundamental","business","industry","technical","news","sentiment","risk","valuation"),
    "review":("thesis",)
}
STATUSES={"pending","pass","partial","blocked","skipped","fail"}
OPTIONAL={"macro"}

def stages_for(d):
    # Preserve exact legacy ledgers; supplied optional datasets require observed analysis.
    extra={}
    if "competitive_analysis" in d:
        extra["competitive"]=("fundamental","business","industry")
    if "financial_health" in d:
        extra["financial_health"]=("fundamental",)
    advanced=bool(d.get("advanced_analysis"))
    if not extra and not advanced:
        return STAGES
    stages={}
    for key,deps in STAGES.items():
        if key=="risk":
            stages.update(extra)
        if key=="thesis" and advanced:
            stages["advanced_analysis"]=("fundamental","technical","valuation")
            deps=deps+("advanced_analysis",)
        stages[key]=deps+tuple(extra) if key in ("risk","valuation","thesis") else deps
    return stages


def plan(d):
    from source_guard import evidence_template
    return {"version":1,"snapshot_fingerprint":fingerprint(d),"scope":"full",
            "stages":{k:{"status":"pending","evidence":[],"notes":""} for k in stages_for(d)},
            "request":{"scope":"full","intent":"general_research","ticker":d["security"]["ticker"],
                       "exchange":d["security"]["exchange"],"currency":d["security"]["currency"],
                       "as_of":d["as_of"],"trade_execution":False,"personalized_advice":False},
            "source_evidence":evidence_template(d),"financial_basis":None,"market_session":None,
            "issuer_classification":None,"valuation_basis":None,"execution":None}

def check(d,ledger):
    issues=[]
    gate=validate(d)
    if gate["errors"]:
        issues.extend(gate["errors"])
    if ledger.get("version")!=1 or ledger.get("scope")!="full" or ledger.get("snapshot_fingerprint")!=fingerprint(d):
        issues.append("Ledger version, scope or snapshot fingerprint mismatch")
    stages=stages_for(d)
    rows=ledger.get("stages")
    if not isinstance(rows,dict) or set(rows)!=set(stages):
        issues.append("Ledger must contain exact stage set")
        rows=rows if isinstance(rows,dict) else {}
    states={}
    for key in stages:
        row=rows.get(key)
        if not isinstance(row,dict):
            row={}
        status=row.get("status")
        states[key]=status
        if not isinstance(status,str) or status not in STATUSES:
            issues.append("Invalid state: "+key)
            continue
        notes=row.get("notes")
        evidence=row.get("evidence")
        if status=="pass":
            if not isinstance(evidence,list) or not evidence or not all(isinstance(x,str) and x.strip() for x in evidence):
                issues.append("Missing observed evidence: "+key)
            if not isinstance(notes,str) or not notes.strip():
                issues.append("Missing notes: "+key)
            for dep in stages[key]:
                if states.get(dep)!="pass":
                    issues.append(key+" cannot pass before "+dep)
        elif key in OPTIONAL and status in ("partial","blocked","skipped"):
            if not isinstance(notes,str) or not notes.strip():
                issues.append("Optional limitation must be documented: "+key)
        else:
            issues.append("Required stage not passed: "+key)
    assessment=evaluate(d)
    if assessment.get("research_status")!="complete":
        issues.append("Research evidence or scenario assessment incomplete")
    # Source verification is not automated. A declared PASS is evidence to audit, not proof.
    return {"status":"ready" if not issues else "blocked","issues":issues,
            "rating":"NO_RATING", "candidate":"NO_RATING",
            "candidate_status":assessment["status"],"review_mode":assessment.get("review_mode"),
            "research_status":"complete" if not issues else "incomplete",
            "scope":"Local consistency checks only; stage evidence and original sources require review."}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    for cmd in ("plan","check"):
        p=sub.add_parser(cmd)
        p.add_argument("--snapshot",required=True)
        p.add_argument("--out",required=True)
        if cmd=="check":
            p.add_argument("--ledger",required=True)
    a=parser.parse_args()
    try:
        from audit import reject_overwrite, decision_audit
        reject_overwrite(a.out,a.snapshot,getattr(a,'ledger',None))
        d=read(a.snapshot)
        if a.command=="plan":
            write(a.out,plan(d))
            return 0
        from publication import authorize
        ledger=read(a.ledger)
        result=authorize(d,ledger)
        result['audit']=decision_audit(d,ledger,result)
        write(a.out,result)
        print(json.dumps(result,indent=2))
        return 0 if result["status"]=="ready" else 2
    except (KeyError,TypeError,ValueError,OSError,AttributeError,OverflowError) as exc:
        print("ERROR:",exc)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
