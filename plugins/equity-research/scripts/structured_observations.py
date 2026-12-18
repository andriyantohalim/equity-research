"""Dated, sourced event and macro observations; never infer missing values."""
from math import isfinite

def validate_observations(d):
    from schema_validator import validate_contract
    known={x["id"] for x in d["sources"]}
    errors=[]
    for key,name in (("events","events"),("macro_observations","macro-observations")):
        if key not in d:
            continue
        try:
            issues=validate_contract("inputs/"+name+".schema.json",d[key])
        except Exception:
            errors.append("Observation schema unavailable: "+key)
            continue
        if issues:
            errors.extend(x["code"]+" at /"+key+x["path"] for x in issues)
            continue
        ids=set()
        for row in d[key]:
            if row["id"] in ids or not set(row["source_ids"])<=known:
                errors.append("Duplicate ID or unknown source: "+key)
            ids.add(row["id"])
            if row["available_on"]>d["as_of"]:
                errors.append("Observation unavailable at cutoff: "+key)
            if key=="events" and row["state"]=="occurred" and (row["event_date"] is None or row["event_date"]>d["as_of"]):
                errors.append("Occurred event has missing/future date")
            if key=="macro_observations" and (not isfinite(row["value"]) or row["kind"]=="actual" and not row["period_end"]<=row["available_on"]):
                errors.append("Invalid actual macro observation")
    from earnings_charts import validate as validate_earnings
    errors.extend(validate_earnings(d))
    from segment_charts import validate as validate_segments
    errors.extend(validate_segments(d))
    from benchmark_charts import validate as validate_benchmark
    errors.extend(validate_benchmark(d))
    return errors
