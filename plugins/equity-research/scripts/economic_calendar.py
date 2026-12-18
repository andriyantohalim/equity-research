"""Validate a sourced calendar and partition upcoming versus released events."""
import argparse
import json
from datetime import timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from macro_data import timestamp, numeric, source, day

ECONOMIC = {"fomc_decision","fomc_minutes","fed_speech","fed_press_conference","cpi","ppi","pce","payrolls","unemployment","initial_claims","continuing_claims","gdp","pmi","retail_sales","oil_inventory","consumer_confidence","wages","other_macro"}
EQUITY = {"earnings_release","earnings_call","guidance","investor_day","product_launch","regulatory_decision","dividend_announcement","ex_dividend","dividend_payment","agm","stock_split","other_corporate"}
STATUS = {"confirmed","tentative","estimated","postponed","completed","cancelled"}

def validate(payload):
    if set(payload) != {"as_of","events"}:
        raise ValueError("invalid calendar envelope")
    cutoff = timestamp(payload["as_of"])
    seen = set()
    if not isinstance(payload["events"], list):
        raise ValueError("events must be list")
    for e in payload["events"]:
        required = {"id","kind","scope","status","scheduled_at","known_at","source","subject"}
        optional = {"scheduled_date","actual","consensus","consensus_at","consensus_source","prior","unit","released_at","actual_source"}
        if not required <= set(e) or set(e) - required - optional:
            raise ValueError("invalid event fields")
        if not isinstance(e["id"], str) or not e["id"].strip() or e["id"] in seen:
            raise ValueError("duplicate or invalid event ID")
        seen.add(e["id"])
        if e["scope"] not in {"economic","equity"} or e["kind"] not in (ECONOMIC if e["scope"] == "economic" else EQUITY):
            raise ValueError("invalid event scope/kind")
        if e["status"] not in STATUS or not isinstance(e["subject"], str) or not e["subject"].strip():
            raise ValueError("invalid event status/subject")
        source(e["source"])
        known = timestamp(e["known_at"])
        scheduled = timestamp(e["scheduled_at"]) if e["scheduled_at"] is not None else None
        if e.get("scheduled_date") is not None:
            scheduled_date = day(e["scheduled_date"])
            if scheduled is not None and scheduled.date() != scheduled_date:
                raise ValueError("schedule date/time mismatch")
        if known > cutoff or (e["status"] == "confirmed" and scheduled is None and e.get("scheduled_date") is None):
            raise ValueError("future knowledge or missing confirmed timestamp")
        release = timestamp(e["released_at"]) if e.get("released_at") else None
        if e["status"] == "completed" and (release is None or release > cutoff):
            raise ValueError("completed event lacks known release")
        if release and (release > cutoff or e["status"] != "completed"):
            raise ValueError("invalid release")
        for key in ("actual","consensus","prior"):
            if e.get(key) is not None:
                numeric(e[key])
                if not isinstance(e.get("unit"), str) or not e["unit"].strip():
                    raise ValueError("missing common unit")
        if e.get("actual") is not None:
            if release is None:
                raise ValueError("actual before release")
            source(e["actual_source"])
        if e.get("consensus") is not None:
            c = timestamp(e["consensus_at"])
            if c > cutoff or c >= (release or scheduled or cutoff):
                raise ValueError("consensus not point in time")
            source(e["consensus_source"])
    return payload["events"]

def calendar(payload, scope, days=30, timezone="Asia/Singapore"):
    if scope not in {"economic","equity"} or days not in {7,30,90}:
        raise ValueError("invalid scope/window")
    cutoff = timestamp(payload["as_of"])
    zone = ZoneInfo(timezone)
    upcoming, unknown, completed = [], [], []
    for e in validate(payload):
        if e["scope"] != scope:
            continue
        row = dict(e)
        t = timestamp(e["scheduled_at"]) if e["scheduled_at"] else None
        row["local_time"] = t.astimezone(zone).isoformat() if t else None
        row["surprise"] = e["actual"] - e["consensus"] if e.get("actual") is not None and e.get("consensus") is not None else None
        if e["status"] == "completed":
            completed.append(row)
        elif e["status"] in {"postponed","tentative","estimated","confirmed"}:
            if e["status"] == "postponed":
                unknown.append(row)
            elif t is None and e.get("scheduled_date") is not None:
                d = day(e["scheduled_date"])
                if cutoff.astimezone(zone).date() <= d <= (cutoff + timedelta(days=days)).astimezone(zone).date():
                    upcoming.append(row)
                else:
                    unknown.append(row)
            elif t is None or t < cutoff:
                unknown.append(row)
            elif t <= cutoff + timedelta(days=days):
                upcoming.append(row)
    upcoming.sort(key=lambda e: (e["local_time"][:10] if e["local_time"] else e["scheduled_date"], e["local_time"] or ""))
    completed.sort(key=lambda e: timestamp(e["released_at"]), reverse=True)
    return {"as_of":payload["as_of"],"scope":scope,"days":days,"timezone":timezone,"upcoming":upcoming,"unresolved_schedule":unknown,"completed":completed,"coverage":"supplied events only"}

def cli(scope):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",required=True)
    p.add_argument("--out",required=True)
    p.add_argument("--days",type=int,choices=[7,30,90],default=30)
    p.add_argument("--timezone",default="Asia/Singapore")
    a=p.parse_args()
    data=json.loads(Path(a.input).read_text(encoding="utf-8"))
    Path(a.out).write_text(json.dumps(calendar(data,scope,a.days,a.timezone),indent=2,allow_nan=False),encoding="utf-8")

if __name__ == "__main__":
    cli("economic")
