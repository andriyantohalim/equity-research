"""Validate qualitative competitive evidence, not the truth of the assessment."""
from peer_selection import nonempty, valid_refs
MOAT = {"switching_costs", "ip_technology", "network_effects", "scale", "brand_pricing", "distribution_ecosystem", "cost_advantage"}
FORCES = {"rivalry", "entrants", "substitutes", "buyer_power", "supplier_power"}
SWOT = {"strength", "weakness", "opportunity", "threat"}

def validate_strategy(d):
    data = d.get("competitive_analysis")
    if not isinstance(data, dict):
        return []
    strategy = data.get("strategy")
    if strategy is None:
        return []
    if not isinstance(strategy, dict):
        return ["competitive strategy must be an object"]
    known = {s["id"] for s in d["sources"]}
    errors = []
    for key, categories, levels in (
        ("moat", MOAT, {"strong", "moderate", "weak", "unknown"}),
        ("forces", FORCES, {"high", "moderate", "low", "unknown"}),
        ("swot", SWOT, {"material", "limited", "unknown"}),
    ):
        rows = strategy.get(key, [])
        if not isinstance(rows, list) or len(rows) > 50:
            errors.append("invalid competitive strategy " + key)
            continue
        seen = set()
        for row in rows:
            if not isinstance(row, dict) or not all(nonempty(row.get(k)) for k in
                    ("dimension", "assessment", "evidence", "counterevidence", "trajectory", "confidence", "indicator")):
                errors.append("incomplete competitive strategy " + key)
                continue
            if row["dimension"] not in categories or row["assessment"] not in levels:
                errors.append("invalid competitive strategy category")
            if key != "swot" and row["dimension"] in seen:
                errors.append("duplicate competitive strategy dimension")
            seen.add(row["dimension"])
            if row["trajectory"] not in ("strengthening", "stable", "deteriorating", "unknown") or row["confidence"] not in ("high", "medium", "low", "unknown"):
                errors.append("invalid competitive strategy trajectory/confidence")
            if not valid_refs(row.get("source_ids"), known):
                errors.append("competitive strategy requires known sources")
    if strategy.get("moat_conclusion") not in ("wide", "narrow", "none_identified", "insufficient_evidence"):
        errors.append("invalid competitive moat conclusion")
    if strategy.get("moat_conclusion") != "insufficient_evidence" and not strategy.get("moat"):
        errors.append("moat conclusion lacks evidence")
    return errors
