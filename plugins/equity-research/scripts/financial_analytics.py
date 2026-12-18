"""Shared point-in-time financial analytics helpers; never a rating authority."""
from datetime import date
from numeric_guard import finite

def ratio(n, d):
    return n / d if finite(n) and finite(d) and d > 0 and finite(n/d) else None

def delta(a, b):
    return a-b if finite(a) and finite(b) and finite(a-b) else None

def total(*xs):
    return sum(xs) if all(finite(x) for x in xs) and finite(sum(xs)) else None

def consecutive(a,b):
    return 330 <= (date.fromisoformat(a["period_end"])-date.fromisoformat(b["period_end"])).days <= 400

def model(name, components, coefficients, classify, sources=()):
    missing=[k for k,v in components.items() if not finite(v)]
    value=None if missing else total(*(components[k]*v for k,v in coefficients.items()))
    return {"model":name,"status":"computed" if finite(value) else "unavailable",
            "value":value,"classification":classify(value) if finite(value) else None,
            "components":components,"missing":missing,"source_ids":sorted(set(sources))}

def annual_rows(snapshot):
    from research import validate
    errors=validate(snapshot)["errors"]
    if errors:
        raise ValueError("; ".join(errors))
    return [r for r in snapshot["financials"] if r["period_type"]=="annual"]

def sources(*rows):
    return sorted({s for r in rows for s in ([r.get("source_id")] + r.get("supporting_source_ids",[])) if isinstance(s,str)})

def run_cli(calculator):
    import argparse
    from research import read
    from audit import reject_overwrite
    from pathlib import Path
    import json
    p=argparse.ArgumentParser()
    p.add_argument("--input",required=True)
    p.add_argument("--out",required=True)
    a=p.parse_args()
    try:
        reject_overwrite(a.out,a.input)
        result=calculator(read(a.input))
        target=Path(a.out)
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("x",encoding="utf-8") as f:
            json.dump(result,f,indent=2,allow_nan=False)
        return 0
    except (ValueError,TypeError,KeyError,AttributeError,OSError,OverflowError) as exc:
        print("Analytics blocked:",exc)
        return 2
