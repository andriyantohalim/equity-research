"""Supplemental observed market valuation and sourced multiple estimates.
Independent of the existing FCFF rating policy. No implicit shares or zero-fill.
"""
from datetime import date
from numeric_guard import finite

def positive(x):
    return finite(x) and x>0

def nonnegative(x):
    return finite(x) and x>=0

def text(x):
    return isinstance(x,str) and bool(x.strip())

METRICS=("revenue","ebitda","net_income","book_equity","free_cash_flow","eps")
METHODS=("pe","ev_ebitda","ev_sales","pb","p_fcf")

def day(x):
    if not isinstance(x,str) or len(x)!=10:
        raise ValueError("Invalid date")
    return date.fromisoformat(x)

def validate_inputs(d):
    errors=[]
    if "market_valuation" not in d:
        if d.get("relative_valuation"):
            errors.append("relative_valuation requires market_valuation inputs")
        return errors
    m=d["market_valuation"]
    if not isinstance(m,dict):
        return ["market_valuation must be an object"]
    known={s["id"] for s in d.get("sources",[]) if isinstance(s,dict) and isinstance(s.get("id"),str)}
    def refs(x):
        return isinstance(x,list) and bool(x) and all(isinstance(v,str) and v in known for v in x)
    if not refs(m.get("source_ids")) or not text(m.get("basis_note")):
        errors.append("market_valuation requires source IDs and basis note")
    if m.get("currency")!=d.get("security",{}).get("currency"):
        errors.append("market_valuation currency mismatch")
    try:
        cutoff=day(d["as_of"])
        price_day=day(m["price_date"])
        balance_day=day(m["balance_date"])
        available=day(m["available_on"])
        end=day(m["earnings_period_end"])
        if not (balance_day<=available<=cutoff and end<=available and price_day<=cutoff):
            errors.append("market_valuation future or inconsistent dates")
        if not 0<=(cutoff-price_day).days<=4 or m.get("latest_completed_session_verified") is not True:
            errors.append("market_valuation requires verified recent regular-session close")
    except (KeyError,TypeError,ValueError):
        errors.append("market_valuation invalid dates")
    prices=d.get("prices",[])
    if d.get("price_basis")!="raw" or not isinstance(prices,list) or not prices or not isinstance(prices[-1],dict) or prices[-1].get("date")!=m.get("price_date") or prices[-1].get("source_id") not in (m.get("source_ids") if isinstance(m.get("source_ids"),list) else []):
        errors.append("market_valuation price must match sourced latest raw bar")
    if not positive(m.get("shares_outstanding")):
        errors.append("market_valuation requires current compatible shares outstanding")
    for k in ("cash","debt","preferred_equity","noncontrolling_interest","other_nonoperating_assets"):
        if k not in m or (m[k] is not None and not nonnegative(m[k])):
            errors.append("market_valuation invalid/missing "+k+" (use explicit null if unknown)")
    if m.get("earnings_basis") not in ("TTM","FY"):
        errors.append("market_valuation requires FY or TTM earnings basis")
    for k in METRICS:
        if k in m and m[k] is not None and not finite(m[k]):
            errors.append("market_valuation invalid "+k)
    rows=d.get("relative_valuation",[])
    if not isinstance(rows,list):
        return errors+["relative_valuation must be an array"]
    seen=set()
    for x in rows:
        if not isinstance(x,dict):
            errors.append("relative_valuation invalid row")
            continue
        method=x.get("method")
        if method not in METHODS or method in seen:
            errors.append("relative_valuation invalid/duplicate method")
        if isinstance(method,str):
            seen.add(method)
        if not positive(x.get("multiple")) or not refs(x.get("source_ids")) or not text(x.get("benchmark_note")):
            errors.append("relative_valuation requires positive benchmark multiple, sources and explanation")
        if x.get("earnings_basis")!=m.get("earnings_basis") or x.get("benchmark_date")!=m.get("price_date"):
            errors.append("relative_valuation benchmark date/basis mismatch")
    return errors

def divide(a,b):
    return a/b if finite(a) and positive(b) else None

def calculate(d):
    errors=validate_inputs(d)
    if errors:
        raise ValueError("; ".join(errors))
    m=d.get("market_valuation")
    if m is None:
        return {"status":"unavailable","reason":"No verified market_valuation inputs supplied","market":{},"relative":[]}
    price=d["prices"][-1]["close"]
    cap=price*m["shares_outstanding"]
    bridge=[m[k] for k in ("cash","debt","preferred_equity","noncontrolling_interest","other_nonoperating_assets")]
    adj=None if any(x is None for x in bridge) else bridge[1]+bridge[2]+bridge[3]-bridge[0]-bridge[4]
    ev=None if adj is None else cap+adj
    multiples={"pe":divide(price,m.get("eps")),"ev_ebitda":divide(ev,m.get("ebitda")),
               "ev_sales":divide(ev,m.get("revenue")),"pb":divide(cap,m.get("book_equity")),
               "p_fcf":divide(cap,m.get("free_cash_flow")),"ps":divide(cap,m.get("revenue"))}
    relative=[]
    for x in d.get("relative_valuation",[]):
        method=x["method"]
        multiple=x["multiple"]
        den=m.get({"pe":"eps","ev_ebitda":"ebitda","ev_sales":"revenue","pb":"book_equity","p_fcf":"free_cash_flow"}[method])
        fair=None
        if positive(den):
            if method=="pe":
                fair=den*multiple
            elif method.startswith("ev_"):
                fair=None if adj is None else (den*multiple-adj)/m["shares_outstanding"]
            else:
                fair=den*multiple/m["shares_outstanding"]
        if fair is not None and (not finite(fair) or fair<0):
            fair=None
        relative.append({"method":method,"benchmark_multiple":multiple,"fair_value_per_share":fair,
                         "valuation_gap":None if fair is None else fair/price-1,
                         "benchmark_note":x["benchmark_note"],"source_ids":sorted(set(x["source_ids"]+m["source_ids"]))})
    return {"status":"partial" if ev is None or any(v is None for v in multiples.values()) or any(x["fair_value_per_share"] is None for x in relative) else "computed",
            "market":{"price":price,"price_date":m["price_date"],"currency":m["currency"],"market_cap":cap,"enterprise_value":ev,
                      "net_ev_adjustment":adj,"multiples":multiples,"earnings_basis":m["earnings_basis"],
                      "earnings_period_end":m["earnings_period_end"],"balance_date":m["balance_date"],
                      "available_on":m["available_on"],"source_ids":m["source_ids"],"basis_note":m["basis_note"]},
            "relative":relative,"limitations":["Market EV differs from DCF-implied EV. Ratios use stated FY/TTM basis; not forward estimates.",
            "Missing components remain unavailable; benchmark selection and dates require source review. Relative estimates do not change rating policy."]}
