"""Shared bounded, point-in-time input contract for supplemental research."""
from datetime import date, timedelta
from numeric_guard import bounded as finite  # bounded domain: abs(x) <= 1e100


def day(x):
    if not isinstance(x, str):
        raise ValueError("expected ISO date")
    d = date.fromisoformat(x)
    if d.isoformat() != x:
        raise ValueError("expected ISO date")
    return d


def ratio(a, b):
    if not finite(a) or not finite(b) or b <= 0:
        return None
    try:
        r = a / b
        return r if finite(r) else None
    except OverflowError:
        return None


def total(*xs):
    return sum(xs) if all(finite(x) for x in xs) and finite(sum(xs)) else None


def diff(a, b):
    return total(a, -b) if finite(b) else None


def product(a, b):
    return a*b if finite(a) and finite(b) and finite(a*b) else None


def growth(a, b):
    r = ratio(a, b)
    return r-1 if r is not None else None


def adjacent(a, b):
    return day(a["date"]) + timedelta(days=1) == day(b["period_start"])


def percentile(value, sample):
    if not finite(value) or not sample or not all(finite(x) for x in sample):
        return None
    return (sum(x < value for x in sample) + .5*sum(x == value for x in sample))/len(sample)


def quantiles(values):
    s = sorted(values)
    def q(p):
        k = (len(s)-1)*p
        i = int(k)
        return s[i]+(s[min(i+1,len(s)-1)]-s[i])*(k-i)
    return {str(int(p*100)):q(p) for p in (.05,.25,.5,.75,.95)} if s else {}


def refs(d, row):
    v=row.get("source_ids")
    known={s["id"] for s in d["sources"]}
    if not isinstance(v,list) or not v or not all(isinstance(x,str) and x in known for x in v) or len(set(v))!=len(v):
        raise ValueError("known unique source IDs required")


def values_ok(row, fields):
    for k,kind in fields.items():
        x=row.get(k)
        if x is None:
            continue
        if kind=="text":
            ok=isinstance(x,str) and bool(x.strip()) and len(x)<=128
        elif kind=="integer":
            ok=type(x) is int and 0<=x<=1000000
        elif kind=="rate":
            ok=finite(x) and 0<=x<=1
        elif kind=="nonnegative":
            ok=finite(x) and x>=0
        else:
            ok=finite(x)
        if not ok:
            raise ValueError("invalid "+k)


def inputs(d, key, fields, basis, sectors, kind="annual", max_rows=40):
    """Return a validated feature or None; absent evidence never becomes zero."""
    all_features=d.get("advanced_analysis",{})
    if not isinstance(all_features,dict):
        raise ValueError("advanced_analysis must be an object")
    if key not in all_features:
        return None
    x=all_features[key]
    if not isinstance(x,dict) or set(x)!={"currency","sector","basis","basis_note","available_on","source_ids","rows"}:
        raise ValueError("invalid feature metadata: "+key)
    refs(d,x)
    cutoff=day(d["as_of"])
    if day(x["available_on"])>cutoff or x["currency"]!=d["security"]["currency"] or x["sector"] not in sectors or x["basis"] not in basis:
        raise ValueError("unsupported or inconsistent feature basis: "+key)
    if not isinstance(x["basis_note"],str) or not x["basis_note"].strip():
        raise ValueError("basis_note required")
    profile=d["security"].get("analytics_profile")
    health=d.get("financial_health",{}).get("sector")
    declared={"public_manufacturing":"operating","private_manufacturing":"operating","nonmanufacturing":"operating","financial":"financial","fund":"fund","nonmanufacturing_operating":"operating","reit":"reit"}
    for value in (profile,health):
        sector=declared.get(value)
        if sector and not (sector==x["sector"] or sector=="financial" and x["sector"]=="bank"):
            raise ValueError("feature sector conflicts with canonical classification")
    rows=x["rows"]
    if not isinstance(rows,list) or len(rows)>max_rows:
        raise ValueError("invalid feature row count")
    prior=None
    ids=set()
    orig={r["period_end"]:r for r in d.get("financials",[]) if r["period_type"]=="annual"}
    if kind=="assumption" and len(rows)!=1:
        raise ValueError("exactly one assumption row required")
    for r in rows:
        allowed={"date","available_on","source_ids"}|set(fields)
        if kind=="annual": allowed.add("period_start")
        if not isinstance(r,dict) or not set(r)<=allowed or not {"date","available_on","source_ids"}<=set(r):
            raise ValueError("unexpected or missing feature row fields")
        refs(d,r)
        end,avail=day(r["date"]),day(r["available_on"])
        if end>cutoff or avail>cutoff:
            raise ValueError("future feature input")
        if kind=="annual":
            start=day(r["period_start"])
            if not (350<=(end-start).days+1<=380 and end<=avail and (prior is None or start>prior)):
                raise ValueError("annual periods overlap, unavailable or incomparable")
            for k in set(fields)&{"revenue","net_income","operating_income","cfo","capex","eps","diluted_shares","assets","equity","debt","cash","gross_profit"}:
                a,b=r.get(k),orig.get(r["date"],{}).get(k)
                if finite(a) and finite(b) and abs(a-b)>max(1e-6,abs(b)*1e-6):
                    raise ValueError("inconsistent canonical annual metric "+k)
        elif kind in ("point","cross_section"):
            if avail>end:
                raise ValueError("look-ahead in point-in-time observation")
            if kind=="point" and prior is not None and end<=prior:
                raise ValueError("point observations must be unique and sorted")
            if kind=="cross_section":
                ident=(r.get("ticker"),r.get("exchange"))
                if not all(isinstance(v,str) and v.strip() and v==v.upper() for v in ident) or ident in ids or (prior is not None and end!=prior):
                    raise ValueError("cross section requires unique uppercase listing IDs and one date")
                ids.add(ident)
        elif kind=="assumption" and (end!=cutoff or avail>end):
            raise ValueError("assumptions must match snapshot as_of")
        values_ok(r,fields)
        prior=end
    return x


def output(x, rows, note, **extra):
    ids=sorted(set(x["source_ids"]+[i for r in x["rows"] for i in r["source_ids"]])) if x else []
    return {"status":"assessed" if x and rows else "unavailable","source_ids":ids,
            "rows":rows,"limitation":note,**extra}
