"""Measure runtime coverage; preserve historical CI floors and expanded release targets."""
import argparse
import json
from pathlib import Path

FLOORS={"overall":70.0,"critical":80.0}
RELEASE_TARGETS={"overall":85.0,"critical":95.0}
BASELINE_CRITICAL=("regulatory_guard.py","security_guard.py","request_classifier.py",
                   "guardrail_engine.py","publication.py","research.py")
TRUST_GROUPS={
    "original":BASELINE_CRITICAL,
    "runtime":("runtime_launcher.py","runtime_bootstrap.py","managed_runtime.py","runtime_recovery.py","runtime_qualification.py","research_preflight.py"),
    "execution":("research_session.py","execution_receipt.py"),
    "scope":("capability_gate.py","acknowledgement_flow.py","output_guard.py","factual_fallback.py","artifact_scope_guard.py"),
    "data":("financial_consistency.py","listing_reconciliation.py","primary_evidence.py"),
    "delivery":("qualified_report.py","scoped_report.py","scoped_export.py","cross_format_delivery.py","qualified_exhibits.py"),
    "review":("review_guard.py","review_payload.py"),
    "privacy":("debug_archive.py","debug_config.py"),
}
CRITICAL=tuple(dict.fromkeys(n for group in TRUST_GROUPS.values() for n in group))

def assess(data,floors=FLOORS):
    files=data.get("files")
    if not isinstance(files,dict) or not files:raise ValueError("Missing coverage file inventory")
    selected={};branch={}
    for path,row in files.items():
        normalized=path.replace("\\","/")
        if not normalized.endswith(".py"):continue
        name=normalized.rsplit("/",1)[-1]
        if name in selected:raise ValueError("Ambiguous coverage file basename")
        s=row["summary"];covered=s["covered_lines"];total=s["num_statements"]
        if type(covered) is not int or type(total) is not int or not 0<=covered<=total:raise ValueError("Invalid coverage counters")
        selected[name]=(covered,total)
        if data.get("meta",{}).get("branch_coverage") is True:
            c,t=s["covered_branches"],s["num_branches"]
            if type(c) is not int or type(t) is not int or not 0<=c<=t:raise ValueError("Invalid branch counters")
            branch[name]=(c,t)
    if not set(CRITICAL)<=set(selected):raise ValueError("Critical files missing from coverage")
    def percent(names,counts=selected):
        rows=[counts[n] for n in names];total=sum(t for _,t in rows)
        if not total:raise ValueError("Empty coverage group")
        return 100*sum(c for c,_ in rows)/total
    measured={"overall":percent(selected),"critical":percent(CRITICAL)}
    baseline=percent(BASELINE_CRITICAL)
    branches=percent(CRITICAL,branch) if branch else None
    ci_measured={"overall":measured["overall"],"critical":baseline}
    blocked=[k for k in floors if ci_measured[k]<floors[k]]
    release_blocked=[k for k,target in RELEASE_TARGETS.items() if measured[k]<target]
    if branches is None or branches<90:release_blocked.append("critical_branches")
    return {"status":"blocked" if blocked else "pass","measured":measured,
            "floors":floors,"ci_measured":ci_measured,"release_targets":RELEASE_TARGETS,"blocked":blocked,
            "critical_branch_coverage":branches,"critical_branch_release_target":90,"critical_files":list(CRITICAL),
            "baseline_critical_files":list(BASELINE_CRITICAL),"trust_groups":{k:percent(v) for k,v in TRUST_GROUPS.items()},
            "release_status":"blocked" if release_blocked else "targets_met","release_blocked":release_blocked,
            "files_measured":len(selected),
            "scope":"Historical CI floors use original trust inventory; expanded release targets use every listed trust module, with no skipped or missing file exemption. Not semantic coverage."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--coverage",required=True)
    p.add_argument("--out")
    p.add_argument("--release",action="store_true")
    a=p.parse_args()
    try:
        result=assess(json.loads(Path(a.coverage).read_text(encoding="utf-8")))
        if a.out:
            with Path(a.out).open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
    except (ValueError,KeyError,TypeError,OSError):return 2
    print(json.dumps(result,indent=2))
    return 2 if result["status"]=="blocked" or (a.release and result["release_status"]!="targets_met") else 0
if __name__=="__main__":raise SystemExit(main())
