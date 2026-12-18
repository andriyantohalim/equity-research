"""Point-in-time inputs and common helpers for supplemental financial screens."""
import datetime as dt
import math
from numeric_guard import bounded

SECTORS = ("public_manufacturing", "nonmanufacturing_operating", "financial", "reit", "other")
FIELDS = ("assets", "liabilities", "equity", "current_assets", "current_liabilities", "retained_earnings",
          "ebit", "revenue", "market_equity", "income_continuing", "cfo", "long_term_debt",
          "gross_profit", "receivables", "net_ppe", "depreciation", "sga")
SIGNED = {"equity", "retained_earnings", "ebit", "income_continuing", "cfo", "gross_profit"}


# Bounded domain shared with the other screens: finite and abs(v) <= 1e100.
num = bounded


def day(v):
    if not isinstance(v, str):
        raise ValueError("date must be ISO YYYY-MM-DD")
    d = dt.date.fromisoformat(v)
    if d.isoformat() != v:
        raise ValueError("date must be ISO YYYY-MM-DD")
    return d


def ratio(a, b):
    if not num(a) or not num(b) or b <= 0:
        return None
    try:
        v = a / b
    except OverflowError:
        return None
    return v if math.isfinite(v) and abs(v) <= 1e100 else None


def subtract(a, b):
    return a-b if num(a) and num(b) else None


def add(a, b):
    return a+b if num(a) and num(b) else None


def adjacent(a, b):
    return day(a["period_end"]) + dt.timedelta(days=1) == day(b["period_start"])


def result(model, components, sources, score=None, **extra):
    missing = [k for k,v in components.items() if v is None]
    return {"model":model, "status":"calculated" if score is not None else "unavailable",
            "score":score, "components":components, "missing":missing, "source_ids":sorted(set(sources)), **extra}


def validate_inputs(d):
    if "financial_health" not in d:
        return []
    errors=[]
    def check(ok, msg):
        if not ok:
            errors.append("financial_health: "+msg)
    known={s["id"] for s in d["sources"]}
    def refs(r):
        v=r.get("source_ids")
        check(isinstance(v,list) and bool(v) and all(isinstance(i,str) and i in known for i in v) and len(set(v))==len(v), "invalid source_ids")
    try:
        x=d["financial_health"]
        if not isinstance(x,dict):
            raise ValueError("expected object")
        asof=day(d["as_of"])
        refs(x)
        check(x.get("sector") in SECTORS, "unsupported sector label")
        check(x.get("currency")==d["security"]["currency"], "currency mismatch")
        check(day(x["available_on"])<=asof, "future classification")
        check(isinstance(x.get("basis_note"),str) and bool(x["basis_note"].strip()), "missing basis note")
        rows=x["annual"]
        if not isinstance(rows,list) or len(rows)>20:
            raise ValueError("annual must be a list of at most 20 rows")
        prev=None
        original={r["period_end"]:r for r in d.get("financials",[]) if r["period_type"]=="annual"}
        for r in rows:
            if not isinstance(r,dict):
                raise ValueError("annual row must be object")
            refs(r)
            a,b,available=map(day,(r["period_start"],r["period_end"],r["available_on"]))
            check(350<=(b-a).days+1<=380 and b<=available<=asof,"invalid annual period or availability")
            check(prev is None or a>prev,"annual rows overlap or out of order")
            prev=b
            for k in FIELDS:
                v=r.get(k)
                check(v is None or (num(v) and (k in SIGNED or v>=0)),"invalid "+k)
            for k in ("assets","liabilities","equity","current_assets","current_liabilities","revenue","gross_profit","cfo"):
                other=original.get(r["period_end"],{}).get(k)
                v=r.get(k)
                if num(v) and num(other):
                    check(abs(v-other)<=max(1e-6,abs(other)*1e-6),"inconsistent financials "+k+" "+r["period_end"])
            a0,l,e=(r.get(k) for k in ("assets","liabilities","equity"))
            if all(num(v) for v in (a0,l,e)):
                check(abs(a0-l-e)<=max(1,abs(a0)*.005),"balance sheet does not reconcile")
            if num(r.get("market_equity")):
                m=day(r["market_equity_date"])
                check(r["market_equity"]>0 and 0<=(b-m).days<=7,"market equity date must match fiscal year end (within seven days)")
            else:
                check(r.get("market_equity_date") is None,"market equity date without value")
            check(r.get("equity_offering") is None or type(r.get("equity_offering")) is bool,"equity_offering must be verified boolean or null")
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError) as exc:
        errors.append("financial_health: invalid input: "+str(exc))
    return errors


def context(d):
    """Validate before every standalone calculation; absent data stays absent."""
    errors=validate_inputs(d)
    if errors:
        raise ValueError("; ".join(errors))
    return d.get("financial_health",{})


def calculate(d):
    """All screens are supplemental. A missing snapshot is not a negative score."""
    import altman
    import piotroski
    import beneish
    x=context(d)
    rows=x.get("annual",[])
    quality=None
    if rows and x.get("sector") in ("public_manufacturing","nonmanufacturing_operating"):
        t=rows[-1]
        quality={"period_end":t["period_end"],"source_ids":t["source_ids"],
                 "cash_conversion":ratio(t.get("cfo"),t.get("income_continuing")),
                 "cash_flow_accruals_to_assets":ratio(subtract(t.get("income_continuing"),t.get("cfo")),t.get("assets")),
                 "limitation":"Cash flow and continuing-income basis must be reconciled; accruals can reflect normal working capital."}
    return {"status":"assessed" if x else "unavailable","sector":x.get("sector"),
            "altman":altman.calculate(d),"piotroski":piotroski.calculate(d),"beneish":beneish.calculate(d),
            "earnings_quality":quality,
            "limitation":"Supplementary accounting screens, not ratings, calibrated default probabilities or evidence of misconduct."}
