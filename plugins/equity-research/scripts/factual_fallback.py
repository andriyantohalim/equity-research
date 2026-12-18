"""Dependency-free, strictly structured factual fallback; no analytical or thesis generation."""
import argparse
import datetime as dt
import json
import math
import re
from pathlib import Path
from urllib.parse import urlsplit,parse_qsl
from guardrail_engine import digest,load_policy
import hashlib
from regulatory_guard import require_policy,check_text
from security_guard import read_json,scan

ROOT=Path(__file__).resolve().parents[1]
LABEL="Execution level: Skills-guided factual brief; bundled analytical engine not executed."
NOTICE="General research information only, not financial or investment advice. Reported observations are not independently verified."
METRICS={"revenue":"Reported revenue","net_income":"Reported net income","cash":"Reported cash",
         "debt":"Reported debt","operating_income":"Reported operating income","close":"Reported closing price",
         "gross_margin":"Reported gross margin","operating_margin":"Reported operating margin","eps":"Reported EPS"}
RUNTIME_REASONS=("supported_interpreter_required","approval_required","state_root_required","inspect_or_choose_fresh_state")

def day(value):
    if not isinstance(value,str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}",value):raise ValueError("Canonical date required")
    return dt.date.fromisoformat(value)

def brief(facts,blocked):
    require_policy();load_policy()
    if not isinstance(blocked,dict) or blocked.get("status")!="blocked" or blocked.get("recovery") not in RUNTIME_REASONS or blocked.get("host_acceptance")!="not_established":
        raise ValueError("Observed blocked bootstrap record required")
    if not isinstance(facts,dict) or set(facts)!={"security","as_of","observations"} or scan(facts):raise ValueError("Only bounded factual fields permitted")
    sec=facts["security"]
    if not isinstance(sec,dict) or set(sec)!={"issuer","ticker","exchange"}:raise ValueError("Explicit issuer identity required")
    if not isinstance(sec["issuer"],str) or not re.fullmatch(r"[\w .,&'()\-]{1,100}",sec["issuer"]) or any(not isinstance(sec[k],str) or not re.fullmatch(r"[A-Z0-9.\-]{1,20}",sec[k]) for k in ("ticker","exchange")):raise ValueError("Invalid identity")
    cutoff=day(facts["as_of"])
    rows=facts["observations"]
    if not isinstance(rows,list) or len(rows)>100:raise ValueError("Bounded reported observations required")
    lines=["# "+sec["issuer"]+" ("+sec["exchange"]+": "+sec["ticker"]+")","",LABEL,
           "As of "+facts["as_of"]+".","",
           "Analytical features withheld because the qualified runtime was unavailable.",
           "Runtime recovery status: "+blocked["recovery"].replace("_"," ")+".",
           "No independently verified research or qualified report artifact is claimed.","","## Reported observations",""]
    seen=set()
    for row in rows:
        if not isinstance(row,dict) or set(row)!={"metric","period_end","published_on","value","unit","source_url"}:raise ValueError("Exact observation fields required")
        metric=row["metric"];value=row["value"];unit=row["unit"]
        if metric not in METRICS or type(value) not in (int,float) or not math.isfinite(value) or abs(value)>1e18:raise ValueError("Invalid reported value")
        if metric in ("gross_margin","operating_margin"):
            if unit!="percent":raise ValueError("Explicit percent unit required")
        elif not isinstance(unit,str) or not re.fullmatch(r"[A-Z]{3}",unit):raise ValueError("Explicit ISO currency required")
        end,published=day(row["period_end"]),day(row["published_on"])
        if not end<=published<=cutoff:raise ValueError("Evidence after cutoff")
        key=(metric,row["period_end"],unit)
        if key in seen:raise ValueError("Duplicate reported observation")
        seen.add(key)
        url=row["source_url"]
        if not isinstance(url,str) or len(url)>1000 or any(ch.isspace() or ch in "<>\x60" for ch in url):raise ValueError("Invalid source locator")
        u=urlsplit(url)
        if u.scheme!="https" or not u.hostname or u.username or u.password or u.fragment or any(re.search(r"token|key|secret|auth|password|signature|credential",k,re.I) for k,_ in parse_qsl(u.query,keep_blank_values=True)):
            raise ValueError("Unsafe source locator")
        lines.extend([METRICS[metric]+" ("+row["period_end"]+"): "+str(value)+" "+unit+". Published "+row["published_on"]+".",
                      "Source: "+url,""])
    if not rows:lines.extend(["No supported reported observations supplied.",""])
    lines.extend(["## Limitations","",NOTICE,""])
    text="\n".join(lines);check_text(text)
    return text

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--facts",required=True);p.add_argument("--bootstrap",required=True);p.add_argument("--out",required=True);p.add_argument("--verify",action="store_true");a=p.parse_args(argv)
    try:
        facts=read_json(a.facts);blocked=read_json(a.bootstrap)
        result=brief(facts,blocked)
        raw=Path(a.out).expanduser()
        if raw.is_symlink():raise ValueError("Symlink output forbidden")
        out=raw.resolve()
        if out.suffix!=".md" or out==ROOT or ROOT in out.parents:raise ValueError("New external Markdown file required")
        if a.verify:
            if out.is_symlink() or out.read_bytes()!=result.encode("utf-8"):raise ValueError("Factual brief differs from permitted input")
            from artifact_scope_guard import assess
            if assess(out)["status"]!="screened_candidate":raise ValueError("Factual brief scope check failed")
        else:
            with out.open("xb") as f:f.write(result.encode("utf-8"))
        print(json.dumps({"status":"hashes_match" if a.verify else "completed","execution_level":"skills_guided_only","rating":"NO_RATING",
                          "delivery_state":"verified_factual_brief" if a.verify else "factual_brief_created",
                          "facts_sha256":digest(facts),"bootstrap_sha256":digest(blocked),
                          "artifact_sha256":hashlib.sha256(out.read_bytes()).hexdigest(),"host_acceptance":"not_established"}));return 0
    except (ValueError,KeyError,TypeError,OSError,OverflowError):
        print(json.dumps({"status":"blocked","delivery_state":"withheld","rating":"NO_RATING"}));return 2
if __name__=="__main__":raise SystemExit(main())
