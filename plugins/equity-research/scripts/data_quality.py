"""Deterministic structural data-quality receipt, not independent source verification."""
from research import validate, METRICS
from guardrail_engine import digest
from source_guard import targets

def inspect(d):
    gate=validate(d)
    if gate["errors"]:
        return {"status":"blocked","errors":gate["errors"],"observations":[],
                "verification":"not_independently_verified"}
    source_map={s["id"]:s for s in d["sources"]}
    def metadata(ids):
        return [{"id":sid,"url":source_map[sid]["url"],
                 "published_on":source_map[sid].get("published_on"),
                 "retrieved_at":source_map[sid].get("retrieved_at")}
                for sid in sorted(set(ids))]
    rows=[]
    def add(pointer,value,ids,**basis):
        rows.append({"pointer":pointer,"value_sha256":digest(value),"sources":metadata(ids),
                     "verification_status":"structurally_checked",**basis})
    for i,row in enumerate(d["financials"]):
        ids=[row["source_id"],*row.get("supporting_source_ids",[])]
        for metric in METRICS:
            if row.get(metric) is not None:
                # Row-level provenance is not proof that every source supports every metric.
                add(f"/financials/{i}/{metric}",row[metric],ids,
                    metric=metric,period=row["period_end"],period_type=row["period_type"],
                    currency=row["currency"],available_on=row["available_on"],
                    provenance_granularity="financial_row")
    for i,row in enumerate(d["prices"]):
        add(f"/prices/{i}",row,[row["source_id"]],period=row["date"],
            currency=d["security"]["currency"],price_basis=d["price_basis"],
            provenance_granularity="price_bar")
    for pointer,(value,ids) in sorted(targets(d).items()):
        if pointer=="/prices" or pointer.startswith("/financials/"):
            continue
        add(pointer,value,ids,provenance_granularity="canonical_input")
    return {"status":"structural_pass","snapshot_sha256":digest(d),
            "observations":rows,"warnings":gate["warnings"],
            "verification":"not_independently_verified",
            "limitations":["Structural validation checks dates, source references, financial identities and price bounds; no external verification.",
                           "Exchange session continuity, corporate actions, source units and accounting comparability require independent evidence."]}

def main():
    import argparse
    from research import read,write
    from audit import reject_overwrite
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",required=True);p.add_argument("--out",required=True)
    a=p.parse_args();reject_overwrite(a.out,a.input)
    result=inspect(read(a.input));write(a.out,result)
    return 0 if result["status"]=="structural_pass" else 2

if __name__=="__main__":
    raise SystemExit(main())
