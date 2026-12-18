"""Bounded host-observation inventory. No raw logs, identifiers or free text.

These records are declarations by the caller, not authenticated host telemetry.
"""
from runtime_profile import ROOT
from research_session import COMMANDS

STAGES=("policy","skill_loading","runtime","acquisition","validation","analysis","acknowledgement","export","review","delivery")
OUTCOMES=("pass","fail","blocked","partial","not_run","unknown")
KINDS=("skill","tool","stage")
TOOLS=("runtime_launcher","research_preflight","research_session","qualified_report","execution_receipt","provider_discovery","public_web","host_export","independent_review","host_delivery_acceptance",*COMMANDS)

def normalize(events):
    if not isinstance(events,list) or len(events)>500:raise ValueError("Bounded event list required")
    installed={p.parent.name for p in (ROOT/"skills").glob("*/SKILL.md")}
    rows=[]
    for i,row in enumerate(events):
        if not isinstance(row,dict) or set(row)!={"stage","kind","name","outcome","duration_ms"}:
            raise ValueError("Exact observation fields required")
        stage,kind,name,outcome,ms=(row[k] for k in ("stage","kind","name","outcome","duration_ms"))
        if stage not in STAGES or kind not in KINDS or outcome not in OUTCOMES:
            raise ValueError("Unknown stage or outcome")
        allowed={"skill":installed,"tool":TOOLS,"stage":STAGES}[kind]
        if name not in allowed or kind=="stage" and name!=stage:
            raise ValueError("Unknown observation identifier")
        if ms is not None and (type(ms) is not int or not 0<=ms<=86400000 or outcome in ("unknown","not_run")):
            raise ValueError("Invalid declared duration")
        rows.append({"sequence":i+1,**row,"evidence":"caller_recorded"})
    return rows

def summarize(rows):
    stages={}
    for stage in STAGES:
        observed=[r for r in rows if r["stage"]==stage]
        states={r["outcome"] for r in observed}
        status=next((v for v in ("fail","blocked","partial","pass","not_run","unknown") if v in states),"unknown")
        stages[stage]={"status":status,"observations":len(observed),"evidence":"caller_recorded" if observed else "unavailable"}
    return stages
