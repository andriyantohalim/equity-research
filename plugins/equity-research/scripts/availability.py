"""Explicit acquisition availability and dependency-safe reporting."""
STATUSES = {"available","partial","missing","access_denied","subscription_required","not_applicable","not_disclosed","stale","conflicting","unverified","provider_error","not_requested"}
UNUSABLE = STATUSES - {"available","partial"}

def record(status, reason=None, attempts=()):
    return {"status":status,"reason":reason,"attempts":list(attempts)}

def validate_availability(d):
    if "data_availability" not in d:
        return []
    from schema_validator import validate_contract
    try:
        issues = validate_contract("common/data-availability.schema.json",d["data_availability"])
    except Exception:
        return ["Availability schema validation unavailable"]
    if issues:
        return [x["code"]+" at /data_availability"+x["path"] for x in issues]
    datasets = d["data_availability"]["datasets"]
    errors = []
    # Dataset statuses cannot contradict canonical usable rows.
    for key in ("financials","prices","valuation"):
        row = datasets.get(key)
        if not row:
            continue
        has_data = bool(d.get(key))
        if row["status"] == "available" and not has_data:
            errors.append(key+" marked available but contains no rows")
        if row["status"] in UNUSABLE and has_data:
            errors.append(key+" unavailable but contains canonical usable rows")
    from research import METRICS
    for pointer in d["data_availability"].get("metric_gaps",{}):
        parts=pointer.split("/")
        if len(parts)!=4 or parts[:2]!=["","financials"] or not parts[2].isdigit() or parts[3] not in METRICS:
            errors.append("Invalid financial metric gap pointer")
            continue
        index=int(parts[2])
        if index>=len(d["financials"]) or d["financials"][index].get(parts[3]) is not None:
            errors.append("Metric gap contradicts canonical value")
    return errors

def coverage_lines(d):
    lines = ["Financial periods: "+str(len(d.get("financials",[]))),
             "Price sessions: "+str(len(d.get("prices",[]))),
             "Valuation scenarios: "+str(len(d.get("valuation",[])))]
    for key,row in sorted(d.get("data_availability",{}).get("datasets",{}).items()):
        lines.append(key+": "+row["status"] + (" — "+row["reason"] if row["reason"] else ""))
    for key,row in sorted(d.get("data_availability",{}).get("metric_gaps",{}).items()):
        lines.append(key+": "+row["status"]+" — "+row["reason"])
    return lines

def readiness(d):
    """Conservative dataset readiness, not publication approval."""
    return {key:("available" if d.get(key) else "unavailable") for key in ("financials","prices","valuation")}
