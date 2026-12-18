"""Bind metric-level source locators and normalized value hashes; no source authenticity claim."""
from research import validate,date,METRICS
from guardrail_engine import digest

def check(snapshot,records):
    if validate(snapshot)["errors"]:raise ValueError("Invalid snapshot")
    expected={f"/financials/{i}/{k}":(row,k) for i,row in enumerate(snapshot["financials"]) for k in METRICS if row.get(k) is not None}
    sources={s["id"]:s for s in snapshot["sources"]}
    seen=set()
    for record in records:
        if set(record)!={"pointer","value_sha256","source_id","locator","first_public_on","normalization_available_on","normalization"}:
            raise ValueError("Unexpected metric evidence fields")
        pointer=record["pointer"]
        if pointer not in expected or pointer in seen:raise ValueError("Unknown or duplicate pointer")
        row,metric=expected[pointer];seen.add(pointer)
        sid=record["source_id"]
        if sid not in sources or sid not in [row["source_id"],*row.get("supporting_source_ids",[])]:raise ValueError("Unknown metric source")
        if record["value_sha256"]!=digest(row[metric]):raise ValueError("Metric digest mismatch")
        if not all(isinstance(record[k],str) and record[k].strip() for k in ("locator","normalization")):raise ValueError("Missing metric locator or normalization")
        first=date(record["first_public_on"]);normal=date(record["normalization_available_on"])
        if not date(row["period_end"])<=first<=normal<=date(row["available_on"])<=date(snapshot["as_of"]):
            raise ValueError("Invalid point-in-time metric evidence")
        if sources[sid].get("published_on") and date(sources[sid]["published_on"])>normal:raise ValueError("Source published after normalization evidence")
    return {"version":1,"snapshot_sha256":digest(snapshot),"matched":len(seen),"required":len(expected),
            "missing":sorted(set(expected)-seen),"status":"structural_pass" if seen==set(expected) else "partial",
            "verification":"not_independently_verified"}
