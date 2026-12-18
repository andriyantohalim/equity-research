"""Validate explicitly justified peer sets; no ticker discovery or inferred comparability."""
RELATIONSHIPS = {"direct", "indirect", "emerging", "substitute", "supplier", "customer", "valuation"}
PURPOSES = {"strategic", "financial", "valuation"}

def nonempty(x):
    return isinstance(x, str) and bool(x.strip())

def identity(row):
    return (row["ticker"].strip().upper(), row["exchange"].strip().casefold())

def valid_refs(refs, known):
    return isinstance(refs, list) and bool(refs) and all(isinstance(x, str) and x in known for x in refs)

def validate_peers(subject, peers, known):
    errors = []
    if not isinstance(peers, list) or len(peers) > 50:
        return ["competitive peers must be an array of at most 50"]
    seen = {identity(subject)}
    for i, row in enumerate(peers):
        prefix = f"competitive peer {i}: "
        if not isinstance(row, dict) or not all(nonempty(row.get(k)) for k in ("ticker", "exchange", "issuer", "reason")):
            errors.append(prefix + "missing identity or justification")
            continue
        key = identity(row)
        if key in seen:
            errors.append(prefix + "duplicate subject or peer")
        seen.add(key)
        relation, purposes = row.get("relationship"), row.get("purposes")
        if not isinstance(relation, str) or relation not in RELATIONSHIPS:
            errors.append(prefix + "invalid relationship")
        if not isinstance(purposes, list) or not purposes or any(not isinstance(x, str) or x not in PURPOSES for x in purposes):
            errors.append(prefix + "invalid purposes")
        elif len(set(purposes)) != len(purposes):
            errors.append(prefix + "duplicate purposes")
        if key[1]=="private" and purposes!=["strategic"]:
            errors.append(prefix + "private peer only eligible for strategic analysis")
        if not valid_refs(row.get("source_ids"), known):
            errors.append(prefix + "missing known source IDs")
    return errors
