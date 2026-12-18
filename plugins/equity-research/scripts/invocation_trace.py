"""Check recorded invocation ordering and exact snapshot binding, not host authenticity."""
import argparse
import json
from pathlib import Path
from guardrail_engine import digest
from workflow import stages_for
from research import validate
from host_capabilities import HOSTS

PREFLIGHT="equity-regulatory-guardrails"
ROOT=Path(__file__).resolve().parents[1]
STAGE_SKILLS={"identity":"equity-data-provider","acquisition":"equity-data-acquisition",
              "validation":"equity-data-validation","fundamental":"fundamental-analysis",
              "business":"business-analysis","industry":"equity-industry-analysis",
              "technical":"technical-analysis","news":"equity-news-analysis",
              "sentiment":"equity-sentiment-analysis","macro":"macroeconomic-analysis",
              "risk":"equity-risk-analysis","valuation":"equity-valuation",
              "thesis":"investment-thesis-analysis","review":"equity-research-quality-review",
              "competitive":"equity-competitive-analysis","financial_health":"equity-financial-health-analysis"}

def check(snapshot,trace):
    if validate(snapshot)["errors"]:raise ValueError("Invalid snapshot")
    if trace.get("host") not in HOSTS or trace.get("snapshot_sha256")!=digest(snapshot):
        raise ValueError("Host or snapshot binding mismatch")
    events=trace.get("events")
    if not isinstance(events,list) or len(events)>1000:raise ValueError("Invalid event list")
    installed={x.parent.name for x in (ROOT/"skills").glob("*/SKILL.md")}
    graph=stages_for(snapshot);passed=set();ids=set();issues=[]
    preflight=False
    for row in events:
        ident=row.get("id");skill=row.get("skill");stage=row.get("stage")
        if not isinstance(ident,str) or not ident.strip() or ident in ids or skill not in installed:
            raise ValueError("Invalid or duplicate observed invocation")
        ids.add(ident)
        if row.get("status")!="observed" or not isinstance(row.get("evidence"),str) or not row["evidence"].strip():
            issues.append("Unobserved invocation: "+ident);continue
        if stage=="preflight" and skill==PREFLIGHT:
            preflight=True;continue
        if not preflight:issues.append("Invocation before regulatory preflight: "+ident);continue
        if stage not in graph:raise ValueError("Unknown workflow stage")
        if (stage in STAGE_SKILLS and skill!=STAGE_SKILLS[stage]) or (stage=="advanced_analysis" and skill not in {"equity-capital-allocation-analysis","equity-economic-profit-analysis","equity-historical-valuation-analysis","equity-growth-quality-analysis","equity-factor-analysis","equity-bank-analysis","equity-reit-analysis","equity-monte-carlo-valuation"}):
            issues.append("Unexpected stage skill: "+stage);continue
        if not set(graph[stage])<=passed:
            issues.append("Stage prerequisites not observed: "+stage);continue
        passed.add(stage)
    if not preflight:issues.append("Regulatory preflight not observed")
    missing=set(graph)-passed-{"macro"}
    if missing:issues.append("Missing required invocations: "+", ".join(sorted(missing)))
    return {"status":"blocked" if issues else "recorded_sequence_pass",
            "snapshot_sha256":digest(snapshot),"observed_stages":sorted(passed),
            "issues":issues,"rating":"NO_RATING","scope":"Caller-recorded observations only; not host authentication or review."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--snapshot",required=True);p.add_argument("--trace",required=True)
    a=p.parse_args()
    try:
        from security_guard import read_json
        result=check(read_json(a.snapshot),read_json(a.trace))
        print(json.dumps(result,indent=2))
        return 2 if result["status"]=="blocked" else 0
    except (ValueError,KeyError,TypeError,OSError,AttributeError):return 2
if __name__=="__main__":raise SystemExit(main())
