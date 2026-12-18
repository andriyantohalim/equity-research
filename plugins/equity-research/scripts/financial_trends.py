"""Comparable annual growth, margins, cash conversion and dividend coverage."""
from financial_analytics import annual_rows, consecutive, finite, ratio, sources, run_cli
from research import fundamentals

def cagr(rows,key):
    if len(rows)<2 or any(not consecutive(b,a) for a,b in zip(rows,rows[1:])):
        return None
    start,end=rows[0].get(key),rows[-1].get(key)
    if not finite(start) or not finite(end) or min(start,end)<=0:
        return None
    return (end/start)**(1/(len(rows)-1))-1

def calculate(snapshot):
    rows=annual_rows(snapshot)
    out=[]
    for i,(r,f) in enumerate(zip(rows,fundamentals(snapshot))):
        p=rows[i-1] if i and consecutive(r,rows[i-1]) else {}
        out.append({**f,"revenue":r.get("revenue"),"net_income":r.get("net_income"),
                    "cash_conversion":ratio(r.get("cfo"),r.get("net_income")),
                    "source_ids":sources(r,p)})
    windows={}
    for years in (3,5,10):
        window=rows[-(years+1):]
        windows[str(years)]={k:cagr(window,k) if len(window)==years+1 else None for k in ("revenue","net_income","eps")}
    return {"as_of":snapshot["as_of"],"periods":out,"cagr":windows,
            "limitations":["CAGR requires positive endpoints and consecutive annual periods; no interpolation. ROIC is approximate under the existing fundamental contract. Source links refer to underlying statements; independently verify comparability."]}

if __name__=="__main__":
    raise SystemExit(run_cli(calculate))
