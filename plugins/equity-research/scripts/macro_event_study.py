"""Close-to-close event study with explicit market session and release timestamps."""
import argparse
import json
from pathlib import Path
from statistics import mean
from event_study import excess_return
from macro_data import timestamp,numeric,source
from economic_calendar import validate

def calculate(payload):
    if set(payload)!={"calendar","benchmark","instrument","price_basis","sessions","session_source"}:
        raise ValueError("invalid event-study envelope")
    cutoff=timestamp(payload["calendar"]["as_of"])
    if payload["price_basis"] not in {"total_return_adjusted","price_return"}:
        raise ValueError("unsupported price basis")
    source(payload["session_source"])
    events=validate(payload["calendar"])
    sessions=[]
    for row in payload["sessions"]:
        if set(row)!={"close_at","instrument_close","benchmark_close","instrument_source","benchmark_source"}:
            raise ValueError("invalid session")
        t=timestamp(row["close_at"])
        a,b=numeric(row["instrument_close"]),numeric(row["benchmark_close"])
        source(row["instrument_source"]);source(row["benchmark_source"])
        if t>cutoff or min(a,b)<=0:
            raise ValueError("future or invalid close")
        sessions.append((t,a,b))
    sessions.sort()
    if any(a[0]==b[0] for a,b in zip(sessions,sessions[1:])):
        raise ValueError("duplicate session")
    releases=[(timestamp(e["released_at"]),e) for e in events if e["status"]=="completed"]
    result=[]
    for t,e in sorted(releases,key=lambda x:x[0]):
        before=[i for i,r in enumerate(sessions) if r[0]<t]
        base=before[-1] if before else None
        out={"id":e["id"],"kind":e["kind"],"released_at":e["released_at"],"source":e["source"],"surprise":e["actual"]-e["consensus"] if e.get("actual") is not None and e.get("consensus") is not None else None,"windows":{}}
        for n in (1,5):
            if base is None or base+n>=len(sessions):
                out["windows"][str(n)]={"status":"insufficient_sessions"}
                continue
            start,end=sessions[base],sessions[base+n]
            # Equality at closing time is ambiguous: do not assume the close incorporated the release.
            if any(r[0]==t for r in sessions):
                out["windows"][str(n)]={"status":"ambiguous_close_timestamp"}
                continue
            overlapping=[other["id"] for other_t,other in releases if start[0]<other_t<=end[0] and other["id"]!=e["id"]]
            ir,br,excess=excess_return(start[1],end[1],start[2],end[2])
            out["windows"][str(n)]={"status":"confounded" if overlapping else "descriptive","start":start[0].isoformat(),"end":end[0].isoformat(),"instrument_return":ir,"benchmark_return":br,"excess_return":excess,"overlapping_event_ids":overlapping}
        result.append(out)
    summaries={}
    for kind in sorted({r["kind"] for r in result}):
        summaries[kind]={}
        for n in ("1","5"):
            candidates=[r["windows"][n]["excess_return"] for r in result if r["kind"]==kind and r["windows"][n]["status"]=="descriptive"]
            summaries[kind][n]={"n":len(candidates),"mean_excess_return":mean(candidates) if len(candidates)>=20 else None}
    return {"as_of":payload["calendar"]["as_of"],"instrument":payload["instrument"],"benchmark":payload["benchmark"],"price_basis":payload["price_basis"],"events":result,"summaries":summaries,"limitations":"Caller must verify complete consecutive joint sessions using session_source; close-to-close windows include other news. Overlaps only among supplied events. Excess return is simple benchmark subtraction, not causal abnormal return."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",required=True);p.add_argument("--out",required=True)
    a=p.parse_args()
    Path(a.out).write_text(json.dumps(calculate(json.loads(Path(a.input).read_text(encoding="utf-8"))),indent=2,allow_nan=False),encoding="utf-8")

if __name__=="__main__":
    main()
