"""Shared acquisition plan; no tool calls, no invented observation receipts."""
from datetime import date
from data_provider import plan

TARGETS = {
    "identity": {"coverage": "Verified listing and reporting currency"},
    "business": {"coverage": "Latest issuer disclosures and material segments"},
    "financials": {"annual_periods": 5, "standalone_quarters": 8},
    "prices": {"sessions": 252, "warmup_sessions": 252},
    "dividends": {"years": 5, "applicability": "verify payer status"},
    "competitive": {"peers_min": 3, "peers_max": 5},
    "events": {"coverage": "Material recent corporate disclosures"},
    "industry": {"coverage": "Material company-specific industry drivers"},
    "macro": {"coverage": "Relevant official economic series"},
    "calendar": {"coverage": "Latest verified issuer and macro dates"},
    "valuation": {"coverage": "Synchronized shares, market EV and assumptions"},
    "news": {"coverage": "Material dated primary disclosures"},
    "consensus": {"coverage": "Comparable authorized pre-release estimates"},
    "sentiment": {"coverage": "Sourced revisions, positioning and sentiment"},
}
CORE=("identity","business","financials","prices","dividends","competitive","events",
      "industry","macro","calendar","valuation","news","sentiment")

def research_plan(security, as_of, inventory, *, datasets=None, allowed_ids=None):
    if not isinstance(security,dict) or any(not isinstance(security.get(k),str) or not security[k].strip()
            for k in ("issuer","ticker","exchange","currency")):
        raise ValueError("Resolved security required")
    if date.fromisoformat(as_of).isoformat()!=as_of:
        raise ValueError("Canonical cutoff date required")
    wanted=list(CORE if datasets is None else datasets)
    if not wanted or any(k not in TARGETS for k in wanted):
        raise ValueError("Unsupported or empty acquisition scope")
    wanted=list(dict.fromkeys(wanted))
    if "identity" not in wanted:
        wanted.insert(0,"identity")
    return {"version":1,"security":{k:security[k] for k in ("issuer","ticker","exchange","currency")},
            "as_of":as_of,"scope":"plan_only","executed":False,
            "datasets":[{"dataset":k,"target":dict(TARGETS[k]),
                         "candidate_ids":plan(k,inventory,allowed_ids=allowed_ids)["candidate_ids"]}
                        for k in wanted]}
