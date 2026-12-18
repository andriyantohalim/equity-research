"""Explicit ADR/local-share, currency and dated earnings-basis reconciliation."""
from research import validate,date,finite
from guardrail_engine import digest
from math import isclose

def reconcile(snapshot,observations):
    if validate(snapshot)["errors"]:raise ValueError("Invalid snapshot")
    keys={"price_date","reporting_currency","trading_currency","local_currency","fx_date","reporting_per_trading","local_per_trading","shares_per_receipt","common_shares","local_close","reported_market_cap","market_cap_basis","earnings","source_ids"}
    if not isinstance(observations,dict) or set(observations)!=keys:raise ValueError("Exact listing metadata required")
    o=observations;ids={s["id"] for s in snapshot["sources"]}
    if not isinstance(o["source_ids"],list) or not o["source_ids"] or not set(o["source_ids"])<=ids:raise ValueError("Listing evidence required")
    if o["trading_currency"]!=snapshot["security"]["currency"] or any(not isinstance(o[k],str) or len(o[k])!=3 or not o[k].isalpha() or o[k]!=o[k].upper() for k in ("reporting_currency","local_currency","trading_currency")):
        raise ValueError("Currency mismatch")
    if not snapshot["prices"] or snapshot["price_basis"]!="raw" or o["price_date"]!=snapshot["prices"][-1]["date"] or o["fx_date"]!=o["price_date"] or date(o["price_date"])>date(snapshot["as_of"]):
        raise ValueError("Synchronized raw closing prices and FX required")
    for k in ("reporting_per_trading","local_per_trading","shares_per_receipt","common_shares"):
        if not finite(o[k]) or o[k]<=0:raise ValueError("Invalid conversion input")
    for currency,rate in (("reporting_currency","reporting_per_trading"),("local_currency","local_per_trading")):
        if o[currency]==o["trading_currency"] and o[rate]!=1:raise ValueError("Same-currency FX must be one")
    if o["reporting_currency"]==o["local_currency"] and o["reporting_per_trading"]!=o["local_per_trading"]:raise ValueError("Inconsistent FX")
    for k in ("local_close","reported_market_cap"):
        if o[k] is not None and (not finite(o[k]) or o[k]<=0):raise ValueError("Invalid market observation")
    price=snapshot["prices"][-1]["close"]
    receipt_cap=price*o["common_shares"]/o["shares_per_receipt"]
    local_equivalent=None if o["local_close"] is None else o["local_close"]/o["local_per_trading"]*o["shares_per_receipt"]
    local_cap=None if local_equivalent is None else local_equivalent*o["common_shares"]/o["shares_per_receipt"]
    basis=o["market_cap_basis"]
    if basis not in ("receipt_implied","local_listing","unknown"):raise ValueError("Invalid market cap basis")
    expected={"receipt_implied":receipt_cap,"local_listing":local_cap,"unknown":None}[basis]
    cap_status="unavailable" if expected is None or o["reported_market_cap"] is None else "consistent" if isclose(expected,o["reported_market_cap"],rel_tol=.005) else "mismatch"
    rows=[];seen=set()
    if not isinstance(o["earnings"],list):raise ValueError("Explicit earnings periods required")
    for row in o["earnings"]:
        if set(row)!={"basis","period_end","available_on","eps_reporting_per_common_share","reported_pe"} or row["basis"] not in ("TTM","FY","FY_ESTIMATE"):
            raise ValueError("Explicit earnings basis required")
        key=(row["basis"],row["period_end"])
        if key in seen:raise ValueError("Duplicate earnings basis")
        seen.add(key)
        end,available,cutoff=map(date,(row["period_end"],row["available_on"],snapshot["as_of"]))
        if available>cutoff or (row["basis"]!="FY_ESTIMATE" and end>available):raise ValueError("Future evidence")
        eps=row["eps_reporting_per_common_share"];pe=row["reported_pe"]
        if eps is not None and not finite(eps) or pe is not None and (not finite(pe) or pe<=0):raise ValueError("Invalid earnings observation")
        normalized=None if eps is None else eps*o["shares_per_receipt"]/o["reporting_per_trading"]
        calculated=price/normalized if normalized is not None and normalized>0 else None
        status="unavailable" if calculated is None or pe is None else "consistent" if isclose(calculated,pe,rel_tol=.01,abs_tol=.05) else "mismatch"
        rows.append({"basis":row["basis"],"period_end":row["period_end"],"eps_trading_per_receipt":normalized,"pe":calculated,"reported_pe":pe,"status":status})
    return {"snapshot_sha256":digest(snapshot),"observations_sha256":digest(o),"receipt_implied_cap":receipt_cap,"local_listing_cap":local_cap,
            "receipt_premium":None if local_equivalent is None else price/local_equivalent-1,"market_cap_status":cap_status,"earnings":rows,
            "status":"blocked" if cap_status=="mismatch" or any(r["status"]=="mismatch" for r in rows) else "consistent" if cap_status=="consistent" and rows and all(r["status"]=="consistent" for r in rows) else "partial",
            "scope":"Arithmetic reconciliation only; explicit source and FX conventions do not establish authenticity."}
