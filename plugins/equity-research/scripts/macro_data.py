"""Point-in-time macro observations; authorized normalized JSON/CSV, no inferred vintages."""
import argparse
import csv
import json
import math
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlsplit

SERIES = {
    "FEDFUNDS": ("monthly", "percent"), "DFEDTARU": ("daily", "percent"),
    "DGS2": ("daily", "percent"), "DGS10": ("daily", "percent"),
    "CPIAUCSL": ("monthly", "index"), "CPILFESL": ("monthly", "index"),
    "PCEPI": ("monthly", "index"), "PCEPILFE": ("monthly", "index"),
    "PPIACO": ("monthly", "index"), "UNRATE": ("monthly", "percent"),
    "PAYEMS": ("monthly", "thousands"), "CES0500000003": ("monthly", "USD/hour"),
    "ICSA": ("weekly", "claims"), "CCSA": ("weekly", "claims"),
    "IC4WSA": ("weekly", "claims"), "GDPC1": ("quarterly", "billions chained USD"),
    "RSAFS": ("monthly", "millions USD"), "UMCSENT": ("monthly", "index"),
    "DCOILWTICO": ("daily", "USD/barrel"), "DCOILBRENTEU": ("daily", "USD/barrel"),
    "DHHNGSP": ("daily", "USD/MMBtu"), "DTWEXBGS": ("daily", "index"),
    "BAMLH0A0HYM2": ("daily", "percent"), "VIXCLS": ("daily", "index"),
}

def timestamp(value):
    if not isinstance(value, str):
        raise ValueError("timestamp must be ISO string")
    t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if t.utcoffset() is None:
        raise ValueError("timezone required")
    return t

def day(value):
    d = date.fromisoformat(value)
    if d.isoformat() != value:
        raise ValueError("date must be YYYY-MM-DD")
    return d

def numeric(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("finite numeric value required")
    return float(value)

def source(value):
    u = urlsplit(value)
    if u.scheme != "https" or not u.hostname or u.username or u.password or u.fragment:
        raise ValueError("source must be a credential-free HTTPS URL")
    if any(k in u.query.lower() for k in ("api_key", "apikey", "token", "secret", "password")):
        raise ValueError("credential in source URL")
    return value

def validate(payload):
    if not isinstance(payload, dict) or set(payload) != {"as_of", "observations"}:
        raise ValueError("expected as_of and observations")
    cutoff = timestamp(payload["as_of"])
    seen = set()
    rows = []
    if not isinstance(payload["observations"], list):
        raise ValueError("observations must be an array")
    for r in payload["observations"]:
        if set(r) != {"series", "period", "available_at", "value", "unit", "source"}:
            raise ValueError("invalid observation fields")
        sid = r["series"]
        if sid not in SERIES or r["unit"] != SERIES[sid][1]:
            raise ValueError("unsupported series or unit mismatch")
        p, a = day(r["period"]), timestamp(r["available_at"])
        if p > a.date() or a > cutoff:
            raise ValueError("future observation or vintage")
        key = (sid, p, a)
        if key in seen:
            raise ValueError("duplicate vintage")
        seen.add(key)
        rows.append(dict(r, value=numeric(r["value"]), source=source(r["source"])))
    return rows

def snapshot(payload, at=None):
    rows = validate(payload)
    cutoff = timestamp(at or payload["as_of"])
    if cutoff > timestamp(payload["as_of"]):
        raise ValueError("snapshot beyond dataset cutoff")
    latest = {}
    for r in sorted(rows, key=lambda r: timestamp(r["available_at"])):
        if timestamp(r["available_at"]) <= cutoff:
            latest[(r["series"], r["period"])] = r
    return sorted(latest.values(), key=lambda r: (r["series"], r["period"]))

def import_csv(path, as_of):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["value"] = float(r["value"])
    p = {"as_of": as_of, "observations": rows}
    validate(p)
    return p

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True)
    p.add_argument("--as-of", help="required for normalized CSV")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    if a.input.endswith(".csv"):
        if not a.as_of:
            p.error("--as-of required for CSV")
        result = import_csv(a.input, a.as_of)
    else:
        result = json.loads(Path(a.input).read_text(encoding="utf-8"))
        validate(result)
    Path(a.out).write_text(json.dumps(result, indent=2, allow_nan=False), encoding="utf-8")

if __name__ == "__main__":
    main()
