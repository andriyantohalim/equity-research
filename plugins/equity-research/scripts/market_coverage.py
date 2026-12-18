"""Historical market data coverage, distinct from latest-session verification."""
from datetime import date

TARGET_SESSIONS = 504

def coverage(snapshot):
    rows = snapshot["prices"]
    cutoff = date.fromisoformat(snapshot["as_of"])
    if not rows:
        return {"sessions": 0, "start": None, "end": None, "age_days": None,
                "target_sessions": TARGET_SESSIONS, "history_sufficient": False,
                "latest_session_verified": False, "source_ids": []}
    dates = [date.fromisoformat(r["date"]) for r in rows]
    if dates != sorted(set(dates)) or dates[-1] > cutoff:
        raise ValueError("Invalid historical market date sequence")
    return {"sessions":len(rows), "start":dates[0].isoformat(), "end":dates[-1].isoformat(),
            "age_days":(cutoff-dates[-1]).days, "target_sessions":TARGET_SESSIONS,
            "history_sufficient":len(rows)>=TARGET_SESSIONS,
            "latest_session_verified":False, "source_ids":sorted({r["source_id"] for r in rows})}

def price_request(as_of):
    """Advisory acquisition target; no provider access or exchange-session attestation."""
    date.fromisoformat(as_of)
    return {"through":as_of,"target_sessions":TARGET_SESSIONS,
            "fields":["date","open","high","low","close","volume"],
            "require_price_basis":True,"require_source_provenance":True,
            "require_exchange_session_verification":True}
