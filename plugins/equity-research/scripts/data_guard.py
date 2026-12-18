"""Data coverage and exchange-aware point-in-time checks for final publication."""
import datetime as dt
from zoneinfo import ZoneInfo
from research import finite, validate

EXCHANGES={"NASDAQ":"NASDAQ","NASDAQ GLOBAL SELECT MARKET":"NASDAQ","NASDAQ GLOBAL MARKET":"NASDAQ","NASDAQ CAPITAL MARKET":"NASDAQ","NYSE":"NYSE","NEW YORK STOCK EXCHANGE":"NYSE"}
ZONE=ZoneInfo("America/New_York")

def completeness_guard(d, ledger, policy):
    gate=validate(d)
    if gate["errors"]:
        return gate["errors"]
    limits=policy["data"]
    issues=[]
    if d.get("synthetic"):
        issues.append("Synthetic research cannot be published as a rating")
    if d["security"]["currency"]!="USD" or d["security"]["exchange"].strip().upper() not in EXCHANGES:
        issues.append("Unsupported listing or currency for current US operating-company policy")
    annual=[x for x in d["financials"] if x["period_type"]=="annual"]
    n=limits["minimum_annual_periods"]
    if len(annual)<n:
        issues.append("Insufficient annual financial periods")
    recent=annual[-n:]
    for row in recent:
        if any(not finite(row.get(k)) for k in limits["required_metrics"]) or not finite(row.get("diluted_shares")) or row["diluted_shares"]<=0:
            issues.append("Missing material annual metrics: "+row["period_end"])
    for a,b in zip(recent,recent[1:]):
        days=(dt.date.fromisoformat(b["period_end"])-dt.date.fromisoformat(a["period_end"])).days
        if not 330<=days<=400:
            issues.append("Non-comparable annual periods")
    cutoff=dt.date.fromisoformat(d["as_of"])
    if not annual or (cutoff-dt.date.fromisoformat(annual[-1]["period_end"])).days>limits["maximum_financial_age_days"]:
        issues.append("Annual financial information is stale")
    if not d["financials"] or (cutoff-max(dt.date.fromisoformat(x["period_end"]) for x in d["financials"])).days>180:
        issues.append("Recent quarterly or annual financial information unavailable")
    basis=ledger.get("financial_basis") if isinstance(ledger,dict) else None
    if not isinstance(basis,dict) or basis.get("accounting_standard")!="US_GAAP" or basis.get("comparable_periods_verified") is not True or not basis.get("source_ids") or not set(basis["source_ids"])<= {s["id"] for s in d["sources"]}:
        issues.append("Comparable GAAP financial basis not verified")
    if len(d["prices"])<limits["minimum_price_sessions"]:
        issues.append("Insufficient historical price sessions")
    return issues

def session_schedule(exchange, start, end):
    # Import only when publication is attempted; absence blocks a rating.
    import pandas_market_calendars as calendars
    schedule=calendars.get_calendar(exchange).schedule(start_date=start,end_date=end)
    return [(idx.date(),row["market_close"].to_pydatetime()) for idx,row in schedule.iterrows()]

def freshness_guard(d,ledger,policy):
    if not isinstance(ledger,dict) or not isinstance(ledger.get("market_session"),dict):
        return ["Exchange session evidence missing"]
    session=ledger["market_session"]
    exchange=EXCHANGES.get(d["security"]["exchange"].strip().upper())
    if exchange is None:
        return ["Unsupported exchange calendar"]
    stamp=dt.datetime.fromisoformat(session["as_of_timestamp"].replace("Z","+00:00"))
    cutoff=dt.date.fromisoformat(d["as_of"])
    if stamp.tzinfo is None or stamp>dt.datetime.now(dt.timezone.utc) or stamp.astimezone(ZONE).date()!=cutoff:
        return ["Invalid as-of timestamp or exchange-local date"]
    if session.get("corporate_actions_verified") is not True or session.get("split_events")!=[]:
        return ["Raw-history corporate actions not verified or split-adjusted history required"]
    if session.get("calendar")!=exchange or not d["prices"]:
        return ["Exchange session calendar or prices missing"]
    n=policy["data"]["minimum_price_sessions"]
    schedule=session_schedule(exchange,cutoff-dt.timedelta(days=max(400,n*2)),cutoff)
    completed=[day.isoformat() for day,close in schedule if close<=stamp]
    if len(completed)<n:
        return ["Calendar does not cover required history"]
    expected=completed[-n:]
    actual=[x["date"] for x in d["prices"][-n:]]
    if actual!=expected or session.get("last_completed_session")!=expected[-1] or d["price_basis"]!="raw":
        return ["Prices do not match latest completed consecutive exchange sessions"]
    return []
