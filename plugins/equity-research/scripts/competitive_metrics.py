"""Deterministic descriptive peer statistics over sourced, normalized observations."""
from statistics import median, quantiles
from datetime import date
from numeric_guard import bounded
from peer_selection import identity, nonempty, valid_refs, validate_peers

# direction is descriptive only, not a desirability or investment rating.
METRICS = {
    "market_cap", "enterprise_value", "revenue", "revenue_growth", "eps_growth",
    "revenue_cagr_3y", "revenue_cagr_5y", "gross_margin", "operating_margin",
    "net_margin", "roic", "roe", "roa", "asset_turnover", "fcf", "fcf_margin",
    "fcf_growth", "cash_conversion", "debt_to_equity", "net_debt_ebitda",
    "interest_coverage", "rd", "rd_intensity", "capex_intensity", "shareholder_yield",
    "pe", "peg", "ev_ebitda", "ev_sales", "p_fcf", "pb", "ps",
    "total_return_1m", "total_return_3m", "total_return_6m", "total_return_1y",
    "total_return_3y", "market_share",
}
MULTIPLES = {"pe", "peg", "ev_ebitda", "ev_sales", "p_fcf", "pb", "ps"}
AMOUNTS = {"market_cap", "enterprise_value", "revenue", "fcf", "rd"}
MARKET = MULTIPLES | {"market_cap", "enterprise_value"} | {m for m in METRICS if m.startswith("total_return")}
RATIOS = METRICS - AMOUNTS - MULTIPLES - {"asset_turnover", "debt_to_equity", "net_debt_ebitda", "interest_coverage", "cash_conversion"}

def day(s):
    if not isinstance(s, str) or len(s) != 10:
        raise ValueError("invalid ISO date")
    return date.fromisoformat(s)

def group_key(row):
    return tuple(row[k] for k in ("metric", "period_end", "basis", "currency", "scope"))

def validate_inputs(d):
    if "competitive_analysis" not in d:
        return []
    data = d["competitive_analysis"]
    if not isinstance(data, dict) or not nonempty(data.get("market")):
        return ["competitive_analysis requires a market definition"]
    known = {s["id"] for s in d["sources"]}
    peers = data.get("peers")
    errors = validate_peers(d["security"], peers, known)
    if errors:
        return errors
    subject = identity(d["security"])
    allowed = {identity(p): set(p["purposes"]) for p in peers}
    allowed[subject] = {"financial", "valuation", "strategic"}
    rows = data.get("observations")
    if not isinstance(rows, list) or len(rows) > 5000:
        return ["competitive observations must be an array of at most 5000"]
    seen = set()
    for i, row in enumerate(rows):
        prefix = f"competitive observation {i}: "
        try:
            if not isinstance(row, dict) or not all(nonempty(row.get(k)) for k in
                    ("ticker", "exchange", "metric", "basis", "currency", "scope", "period_end", "available_on")):
                raise ValueError("missing identity, metric or comparison basis")
            key, metric, value = identity(row), row["metric"], row.get("value")
            if key not in allowed or metric not in METRICS:
                raise ValueError("unknown peer or metric")
            purpose = "valuation" if metric in MULTIPLES else "strategic" if metric == "market_share" else "financial"
            if key[1]=="private" and metric!="market_share":
                raise ValueError("private peer financial/valuation data not supported")
            if purpose not in allowed[key]:
                raise ValueError("peer not eligible for this metric")
            if not day(row["period_end"]) <= day(row["available_on"]) <= day(d["as_of"]):
                raise ValueError("future or inconsistent observation date")
            if "session_note" in row and not nonempty(row["session_note"]):
                raise ValueError("invalid session note")
            if metric in MARKET and row["period_end"] != d["as_of"] and not nonempty(row.get("session_note")):
                raise ValueError("market observations require synchronized date or session note")
            if metric in AMOUNTS:
                if len(row["currency"]) != 3 or not row["currency"].isupper():
                    raise ValueError("absolute amounts require normalized ISO currency")
            elif row["currency"] != "NA":
                raise ValueError("dimensionless metrics require currency NA")
            if not bounded(value):
                raise ValueError("nonfinite or invalid value; omit unavailable observations")
            if metric in MULTIPLES and value <= 0:
                raise ValueError("nonmeaningful multiple")
            if metric == "market_share" and not 0 <= value <= 1:
                raise ValueError("market share outside [0,1]")
            if not valid_refs(row.get("source_ids"), known):
                raise ValueError("missing known source IDs")
            unique = (key, group_key(row))
            if unique in seen:
                raise ValueError("duplicate observation")
            seen.add(unique)
        except (ValueError, TypeError, KeyError, AttributeError, OverflowError) as exc:
            errors.append(prefix + str(exc))
    # Share groups cannot exceed the stated common denominator (small rounding tolerance).
    shares = {}
    for row in rows:
        if isinstance(row, dict) and row.get("metric") == "market_share" and not errors:
            key = group_key(row)
            shares[key] = shares.get(key, 0) + row["value"]
    if any(v > 1.005 for v in shares.values()):
        errors.append("competitive market shares exceed common denominator")
    return errors

def calculate(d):
    errors = validate_inputs(d)
    if errors:
        raise ValueError("; ".join(errors))
    data = d.get("competitive_analysis")
    if data is None:
        return {"status": "unavailable", "reason": "No competitive dataset supplied", "groups": [], "peers": []}
    subject = identity(d["security"])
    groups = {}
    for row in data["observations"]:
        groups.setdefault(group_key(row), []).append(row)
    output = []
    for key, rows in sorted(groups.items()):
        own = next((r for r in rows if identity(r) == subject), None)
        peer_rows = [r for r in rows if identity(r) != subject]
        vals = sorted(r["value"] for r in peer_rows)
        x = own["value"] if own else None
        enough = len(vals) >= 3
        stats = {"median": median(vals), "min": min(vals), "max": max(vals),
                 "quartiles": quantiles(vals, n=4, method="inclusive"),
                 "subject_rank_desc": 1 + sum(v > x for v in vals) if x is not None else None,
                 "subject_percentile": (sum(v < x for v in vals) + .5 * sum(v == x for v in vals)) / len(vals) if x is not None else None} if enough else None
        output.append({"metric": key[0], "period_end": key[1], "basis": key[2], "currency": key[3],
                       "scope": key[4], "subject_value": x, "peer_count": len(vals),
                       "statistics": stats, "observations": rows,
                       "source_ids": sorted({s for r in rows for s in r["source_ids"]})})
    return {"status": "available" if any(g["statistics"] and g["subject_value"] is not None for g in output) else "partial",
            "market": data["market"], "peers": data["peers"], "groups": output,
            "limitations": ["Exact period, basis, currency and scope matching; no automatic normalization or inference.",
                            "Minimum three peers for descriptive statistics; descending rank is not a quality score.",
                            "Observations must be independently sourced or reproducibly derived; validation is not fact checking."]}
