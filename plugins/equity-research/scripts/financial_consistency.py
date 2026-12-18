"""Check stated numeric claims against matching canonical rows and bundled calculations."""
from math import isclose
from research import validate,fundamentals,technical,finite,METRICS
from guardrail_engine import digest

def check(snapshot,claims):
    if validate(snapshot)["errors"]:raise ValueError("Invalid snapshot")
    if not isinstance(claims,list):raise ValueError("Explicit claim inventory required")
    raw={(r["period_type"],r["period_end"]):r for r in snapshot["financials"]}
    annual={r["period_end"]:r for r in fundamentals(snapshot)}
    prices={r["date"]:r for r in technical(snapshot)}
    ids={s["id"] for s in snapshot["sources"]}
    rows=[];seen=set()
    for claim in claims:
        if not isinstance(claim,dict) or set(claim)!={"dataset","period","metric","value","source_id","absolute_tolerance"}:
            raise ValueError("Exact numerical claim envelope required")
        dataset,period,metric=claim["dataset"],claim["period"],claim["metric"]
        if not all(isinstance(x,str) and x for x in (dataset,period,metric)) or claim["source_id"] not in ids:
            raise ValueError("Claim identity/source invalid")
        key=(dataset,period,metric)
        if key in seen:raise ValueError("Duplicate claim")
        seen.add(key)
        v,tol=claim["value"],claim["absolute_tolerance"]
        if not finite(tol) or not 0<=tol or (v is not None and not finite(v)):
            raise ValueError("Invalid claim or tolerance")
        # Rounding tolerance is explicitly supplied in the canonical unit; cap
        # at half a displayed percent point for dimensionless ratios.
        if dataset in ("annual","quarter") and metric in METRICS:
            actual=raw.get((dataset,period),{}).get(metric)
        elif dataset=="fundamentals" and metric in ("revenue_growth","gross_margin","operating_margin","net_margin","fcf","fcf_margin","current_ratio","debt_to_equity","roe","roic_approx","dilution"):
            actual=annual.get(period,{}).get(metric)
            if metric!="fcf" and tol>0.005:raise ValueError("Excessive ratio tolerance")
        elif dataset=="technical" and metric in ("close","sma20","sma50","sma200","ema12","ema26","macd","macd_signal","rsi14","atr14","drawdown","volatility20_annualized"):
            actual=prices.get(period,{}).get(metric)
            if metric=="rsi14" and (tol>0.5 or v is not None and not 0<=v<=100):raise ValueError("Invalid RSI range or tolerance")
        else:raise ValueError("Unsupported metric claim")
        if actual is None:status="unavailable" if v is None else "unsupported"
        elif v is None:status="omitted"
        else:status="consistent" if isclose(actual,v,rel_tol=1e-12,abs_tol=tol) else "mismatch"
        rows.append({"dataset":dataset,"period":period,"metric":metric,"reported":v,"computed":actual,
                     "source_id":claim["source_id"],"status":status})
    blocked=any(r["status"] in ("mismatch","unsupported") for r in rows)
    return {"snapshot_sha256":digest(snapshot),"claims_sha256":digest(claims),"rows":rows,
            "status":"blocked" if blocked else "partial" if not rows or any(r["status"]!="consistent" for r in rows) else "consistent",
            "scope":"Numerical agreement on declared claims only; no source truth or narrative verification."}
