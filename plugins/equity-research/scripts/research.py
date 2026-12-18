"""Portable deterministic research CLI. Source review remains a human/agent task."""
import argparse
import datetime as dt
import json
import math
import os
from pathlib import Path
import re
import statistics
import sys
import urllib.request
from urllib.parse import urlparse

METRICS = ("revenue", "gross_profit", "operating_income", "net_income", "cfo",
           "capex", "assets", "liabilities", "equity", "current_assets",
           "current_liabilities", "debt", "cash", "diluted_shares", "tax_rate", "eps", "retained_earnings", "market_cap_at_period_end",
           "long_term_debt", "shares_issued", "receivables", "ppe_net", "depreciation", "sga",
           "interest_expense", "ebitda", "gnp_price_index_1968", "funds_from_operations_ohlson", "income_continuing_operations", "current_debt", "income_taxes_payable", "depreciation_amortization")


from numeric_guard import finite,ratio,sub,avg


def date(x):
    if not isinstance(x, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", x):
        raise ValueError("expected YYYY-MM-DD")
    return dt.date.fromisoformat(x)


def read(path):
    from security_guard import read_json
    return read_json(path)


def write(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def validate(d):
    errors, warnings = [], []
    def check(ok, msg):
        if not ok:
            errors.append(msg)
    def arr(name):
        x = d.get(name, [])
        if not isinstance(x, list) or any(not isinstance(y, dict) for y in x):
            errors.append(name + " must be an array of objects")
            return []
        return x
    if not isinstance(d, dict):
        return {"status": "blocked", "errors": ["expected object"], "warnings": []}
    from schema_validator import research_errors
    schema_errors = research_errors(d)
    if schema_errors:
        return {"status":"blocked","errors":schema_errors,"warnings":[]}
    for k in ("security", "as_of", "sources", "financials", "prices", "price_basis"):
        check(k in d, "missing " + k)
    try:
        asof = date(d.get("as_of"))
    except (ValueError, TypeError):
        asof = dt.date.min
        errors.append("invalid as_of")
    s = d.get("security")
    if not isinstance(s, dict):
        s = {}
    for k in ("issuer", "ticker", "exchange", "currency"):
        check(isinstance(s.get(k), str) and bool(s[k].strip()), "missing security." + k)
    check(isinstance(s.get("currency"), str) and bool(re.fullmatch("[A-Z]{3}", s["currency"])), "currency must be ISO-style uppercase 3 letters")
    check(s.get("analytics_profile", "unknown") in ("public_manufacturing","private_manufacturing","nonmanufacturing","financial","fund","unknown"), "invalid analytics_profile")
    check(d.get("price_basis") in ("raw", "split_adjusted", "total_return_adjusted"), "invalid price_basis")
    check(type(d.get("synthetic", False)) is bool, "synthetic must be boolean")
    sources = {}
    for i, row in enumerate(arr("sources")):
        label = f"sources[{i}]"
        sid = row.get("id")
        if not isinstance(sid, str) or not sid or sid in sources:
            errors.append(label + " missing/duplicate ID")
            continue
        sources[sid] = row
        try:
            u = urlparse(row.get("url", ""))
            check(u.scheme in ("http", "https") and bool(u.hostname) and not u.username and not u.password, label + " invalid URL")
            t = dt.datetime.fromisoformat(row["retrieved_at"].replace("Z", "+00:00"))
            check(t.tzinfo is not None, label + " retrieval timestamp lacks timezone")
            if row.get("published_on") is not None:
                check(date(row["published_on"]) <= asof, label + " published after as_of")
        except (KeyError, ValueError, TypeError, AttributeError):
            errors.append(label + " invalid source timestamp or URL")
    def ref(sid, label):
        check(isinstance(sid, str) and sid in sources, label + " unknown source")
    def refs(xs, label, required=False):
        if not isinstance(xs, list) or (required and not xs):
            errors.append(label + " missing or invalid source_ids")
            return
        for x in xs:
            ref(x, label)
    financials = arr("financials")
    seen, prev = set(), {}
    for i, row in enumerate(financials):
        label = f"financials[{i}]"
        ref(row.get("source_id"), label)
        refs(row.get("supporting_source_ids", []), label)
        typ = row.get("period_type")
        check(typ in ("annual", "quarter"), label + " invalid period_type")
        check(row.get("currency") == s.get("currency"), label + " currency mismatch")
        try:
            end, avail = date(row["period_end"]), date(row["available_on"])
            check(end <= avail <= asof, label + " invalid/future availability")
            key = (str(typ), end)
            check(key not in seen, label + " duplicate period")
            check(end > prev.get(str(typ), dt.date.min), label + " periods not chronological")
            seen.add(key)
            prev[str(typ)] = end
        except (ValueError, KeyError, TypeError):
            errors.append(label + " invalid period date")
        for k in METRICS:
            v = row.get(k)
            check(v is None or finite(v), label + " invalid " + k)
        for k in ("capex", "debt", "cash", "diluted_shares", "assets", "current_assets", "current_liabilities", "market_cap_at_period_end", "long_term_debt", "shares_issued", "receivables", "ppe_net", "depreciation", "sga", "interest_expense", "current_debt", "depreciation_amortization"):
            v = row.get(k)
            if finite(v):
                check(v >= 0, label + " negative " + k)
        if finite(row.get("tax_rate")):
            check(0 <= row["tax_rate"] <= 1, label + " tax_rate outside [0,1]")
        a, l, e = (row.get(k) for k in ("assets", "liabilities", "equity"))
        if all(finite(x) for x in (a, l, e)):
            check(abs(a-l-e) <= max(1, abs(a)*0.005), label + " balance sheet fails 0.5% tolerance")
    prices = arr("prices")
    prev_date = dt.date.min
    for i, row in enumerate(prices):
        label = f"prices[{i}]"
        ref(row.get("source_id"), label)
        try:
            day = date(row["date"])
            check(prev_date < day <= asof, label + " duplicate, unsorted or future date")
            prev_date = day
        except (ValueError, KeyError, TypeError):
            errors.append(label + " invalid session date")
        o,h,l,c,v = (row.get(k) for k in ("open","high","low","close","volume"))
        check(all(finite(x) for x in (o,h,l,c,v)) and 0 < l <= min(o,c) <= max(o,c) <= h and v >= 0,
              label + " invalid OHLCV")
    seen = set()
    for i, row in enumerate(arr("valuation")):
        label = f"valuation[{i}]"
        name = row.get("name")
        check(isinstance(name, str) and bool(name.strip()) and name not in seen, label + " invalid/duplicate name")
        if isinstance(name, str):
            seen.add(name)
        flows = row.get("fcff")
        check(isinstance(flows, list) and 0 < len(flows) <= 50 and all(finite(x) for x in flows), label + " invalid FCFF")
        w,g,c,b,n,adj = (row.get(k, 0) if k == "other_equity_adjustments" else row.get(k)
                         for k in ("wacc","growth","cash","debt","shares","other_equity_adjustments"))
        check(all(finite(x) for x in (w,g,c,b,n,adj)) and w > 0 and -1 < g < w and c >= 0 and b >= 0 and n > 0,
              label + " invalid DCF inputs (WACC must exceed growth)")
        check(isinstance(row.get("assumption_note"), str) and bool(row["assumption_note"].strip()), label + " missing assumption note")
        refs(row.get("source_ids"), label, required=True)
    for i, section in enumerate(arr("sections")):
        label = f"sections[{i}]"
        check(isinstance(section.get("title"), str) and bool(section["title"].strip()), label + " missing title")
        claims = section.get("claims")
        if not isinstance(claims, list):
            errors.append(label + " invalid claims")
            continue
        for claim in claims:
            if not isinstance(claim, dict):
                errors.append(label + " invalid claim")
                continue
            check(isinstance(claim.get("text"), str) and bool(claim["text"].strip()), label + " missing claim text")
            check(claim.get("kind") in ("fact","assumption","estimate","opinion"), label + " invalid claim kind")
            refs(claim.get("source_ids"), label, required=claim.get("kind") in ("fact","estimate","opinion"))
    from valuation_metrics import validate_inputs
    if not errors:
        errors.extend(validate_inputs(d))
        from dividend_metrics import validate_inputs as validate_dividends
        errors.extend(validate_dividends(d))
        from financial_health import validate_inputs as validate_health
        errors.extend(validate_health(d))
        from competitive_metrics import validate_inputs as validate_competitive
        from competitive_strategy import validate_strategy
        errors.extend(validate_competitive(d))
        errors.extend(validate_strategy(d))
        from advanced_analysis import validate_inputs as validate_advanced
        errors.extend(validate_advanced(d))
        from report_model import validate_report_inputs
        errors.extend(validate_report_inputs(d))
        from corporate_events import validate_snapshot as validate_corporate_events
        errors.extend(validate_corporate_events(d))
    from availability import validate_availability
    errors.extend(validate_availability(d))
    if not errors and any(row['status'] not in ('available','not_requested','not_applicable') for row in d.get('data_availability',{}).get('datasets',{}).values()):
        warnings.append('Some requested datasets are incomplete or unavailable')
    if not errors and d.get('data_availability',{}).get('metric_gaps'):
        warnings.append('Some financial metrics are unavailable')
    if not errors:
        from structured_observations import validate_observations
        errors.extend(validate_observations(d))
    if not sources:
        warnings.append("No sources")
    if len([x for x in financials if x.get("period_type") == "annual"]) < 5:
        warnings.append("Fewer than five annual financial periods")
    if len(prices) < 252:
        warnings.append("Fewer than 252 price sessions; warm-up may be insufficient")
    if asof != dt.date.min and prev_date != dt.date.min and (asof-prev_date).days > 7:
        warnings.append("Latest price is over seven calendar days old; verify exchange calendar")
    if not d.get("valuation"):
        warnings.append("No valuation scenarios")
    if not d.get("sections"):
        warnings.append("No reviewed narrative sections; report is partial")
    return {"status":"blocked" if errors else ("partial" if warnings else "pass"),
            "errors":errors,"warnings":warnings,
            "coverage":{"sources":len(sources),"financial_periods":len(financials),"price_sessions":len(prices)},
            "scope":"Structural checks only; independently verify provenance, currency, freshness and material claims."}


def fundamentals(d):
    rows = [r for r in d["financials"] if r["period_type"] == "annual"]
    out = []
    for i,r in enumerate(rows):
        p = rows[i-1] if i and 330 <= (date(r["period_end"])-date(rows[i-1]["period_end"])).days <= 400 else {}
        g = r.get
        def ic(x):
            debt,equity,cash = (x.get(k) for k in ("debt","equity","cash"))
            return debt+equity-cash if all(finite(v) for v in (debt,equity,cash)) else None
        tax,ebit = g("tax_rate"),g("operating_income")
        nopat = ebit*(1-tax) if finite(tax) and finite(ebit) else None
        fcf = sub(g("cfo"),g("capex"))
        calculated={"period_end":g("period_end"),"source_id":g("source_id"),
                    "revenue_growth":ratio(sub(g("revenue"),p.get("revenue")),p.get("revenue")),
                    "gross_margin":ratio(g("gross_profit"),g("revenue")),
                    "operating_margin":ratio(ebit,g("revenue")),
                    "net_margin":ratio(g("net_income"),g("revenue")),
                    "fcf":fcf,"fcf_margin":ratio(fcf,g("revenue")),
                    "current_ratio":ratio(g("current_assets"),g("current_liabilities")),
                    "debt_to_equity":ratio(g("debt"),g("equity")),
                    "roe":ratio(g("net_income"),avg(g("equity"),p.get("equity"))),
                    "roic_approx":ratio(nopat,avg(ic(r),ic(p))),
                    "dilution":ratio(sub(g("diluted_shares"),p.get("diluted_shares")),p.get("diluted_shares"))}
        if d.get("schema_version")==2:
            from metric_registry import metrics, missing_inputs
            for metric in metrics():
                if missing_inputs(metric,r,p):
                    calculated[metric]=None
        out.append(calculated)
    return out


def smooth(xs,n,alpha):
    out, warm, prev = [], [], None
    for x in xs:
        if x is None:
            warm,prev = [],None
            out.append(None)
            continue
        if prev is None:
            warm.append(x)
            if len(warm) == n:
                prev = sum(warm)/n
        else:
            prev = prev + alpha*(x-prev)
        out.append(prev)
    return out


def sma(xs,n):
    return [sum(xs[i-n+1:i+1])/n if i+1>=n else None for i in range(len(xs))]


def technical(d):
    rows=d["prices"]
    c=[r["close"] for r in rows]
    v=[r["volume"] for r in rows]
    delta=[None]+[b-a for a,b in zip(c,c[1:])] if c else []
    gains=smooth([max(x,0) if x is not None else None for x in delta],14,1/14)
    losses=smooth([max(-x,0) if x is not None else None for x in delta],14,1/14)
    e12,e26=smooth(c,12,2/13),smooth(c,26,2/27)
    macd=[sub(a,b) for a,b in zip(e12,e26)]
    sig=smooth(macd,9,2/10)
    tr=[max(r["high"]-r["low"],abs(r["high"]-c[i-1]),abs(r["low"]-c[i-1])) if i
        else r["high"]-r["low"] for i,r in enumerate(rows)]
    atr=smooth(tr,14,1/14)
    ma20,ma50,ma200,va=sma(c,20),sma(c,50),sma(c,200),sma(v,20)
    returns=[None]+[b/a-1 for a,b in zip(c,c[1:])] if c else []
    peak=0
    out=[]
    for i,r in enumerate(rows):
        peak=max(peak,c[i])
        g,l=gains[i],losses[i]
        rsi=None if g is None or l is None else (50 if g==l==0 else (100 if l==0 else 100-100/(1+g/l)))
        vol=statistics.stdev(returns[i-19:i+1])*math.sqrt(252) if i>=20 else None
        out.append({"date":r["date"],"source_id":r["source_id"],"close":c[i],"volume":v[i],
                    "sma20":ma20[i],"sma50":ma50[i],"sma200":ma200[i],"ema12":e12[i],"ema26":e26[i],
                    "macd":macd[i],"macd_signal":sig[i],"macd_hist":sub(macd[i],sig[i]),
                    "rsi14":rsi,"atr14":atr[i],"volume_sma20":va[i],
                    "daily_return":returns[i],"volatility20_annualized":vol,"drawdown":c[i]/peak-1})
    return out


def dcf(row, w=None, g=None):
    w=row["wacc"] if w is None else w
    g=row["growth"] if g is None else g
    if not (w>0 and -1<g<w):
        return None
    flows=row["fcff"]
    pv=sum(f/(1+w)**i for i,f in enumerate(flows,1))
    tv=flows[-1]*(1+g)/(w-g)
    ev=pv+tv/(1+w)**len(flows)
    equity=ev+row["cash"]-row["debt"]+row.get("other_equity_adjustments",0)
    return {"pv_fcff":pv,"terminal_value":tv,"pv_terminal_value":tv/(1+w)**len(flows),
            "enterprise_value":ev,"equity_value":equity,"per_share":equity/row["shares"],
            "terminal_value_share":None if ev<=0 else tv/(1+w)**len(flows)/ev,
            "forecast":[{"year":i,"fcff":f,"discount_factor":1/(1+w)**i,"pv_fcff":f/(1+w)**i} for i,f in enumerate(flows,1)]}


def valuation(d):
    out=[]
    for row in d.get("valuation",[]):
        base=dcf(row)
        grid=[{"wacc":w,"growth":g,"per_share":res["per_share"] if res else None}
              for w in [row["wacc"]+i*.01 for i in (-2,-1,0,1,2)]
              for g in [row["growth"]+i*.005 for i in (-2,-1,0,1,2)]
              for res in [dcf(row,w,g)]]
        implied=None
        if d["prices"] and d["price_basis"] == "raw" and d["prices"][-1]["date"] == d["as_of"] and row["fcff"][-1]>0:
            price=d["prices"][-1]["close"]
            target_ev=price*row["shares"]-row["cash"]+row["debt"]-row.get("other_equity_adjustments",0)
            required_tv=(target_ev-base["pv_fcff"])*(1+row["wacc"])**len(row["fcff"])
            den=required_tv+row["fcff"][-1]
            if den>0:
                candidate=(required_tv*row["wacc"]-row["fcff"][-1])/den
                if -1<candidate<row["wacc"]:
                    implied=candidate
        out.append({"name":row["name"],**base,"implied_terminal_growth":implied,"sensitivity":grid,
                    "assumption_note":row["assumption_note"],"source_ids":row["source_ids"]})
    return out


def envelope(d, data, skill=None, gate=None):
    if d.get("schema_version")==2 and skill is not None:
        from skill_contracts import build_result
        return build_result(d,skill,data,gate or validate(d))
    return {"security":d["security"],"as_of":d["as_of"],"synthetic":d.get("synthetic",False),
            "price_basis":d["price_basis"],"data":data}


def sec(cik, agent, out):
    if not re.fullmatch(r"\d{1,10}", cik) or not agent or "@" not in agent:
        raise ValueError("SEC requires numeric CIK and descriptive user agent with contact email")
    url=f"https://data.sec.gov/api/xbrl/companyfacts/CIK{int(cik):010d}.json"
    request=urllib.request.Request(url,headers={"User-Agent":agent,"Accept":"application/json"})
    from security_guard import sec_open
    with sec_open(request,timeout=30) as r:
        raw=r.read(50_000_001)
    if len(raw)>50_000_000:
        raise ValueError("SEC payload exceeds size limit")
    write(out,{"url":url,"retrieved_at":dt.datetime.now(dt.timezone.utc).isoformat(),"raw":json.loads(raw)})


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    subs=parser.add_subparsers(dest="command",required=True)
    for command in ("validate","fundamentals","technical","valuation","valuation-metrics","dividends","competitive","financial-health","advanced-analysis","charts","report","run"):
        p=subs.add_parser(command)
        p.add_argument("--input",required=True)
        p.add_argument("--out",required=True)
        if command=="report":
            p.add_argument("--formats",default="docx,xlsx,pptx,pdf,html")
            p.add_argument("--ledger",help="Matching full-research workflow ledger; omit for partial reports")
    p=subs.add_parser("sec")
    p.add_argument("--cik",required=True)
    p.add_argument("--user-agent",default=os.environ.get("SEC_USER_AGENT"))
    p.add_argument("--out",required=True)
    args=parser.parse_args(argv)
    try:
        if args.command=="sec":
            sec(args.cik,args.user_agent,args.out)
            return 0
        from audit import reject_overwrite
        reject_overwrite(args.out,args.input,getattr(args,'ledger',None))
        if args.command=='report' and Path(args.out).exists() and any(Path(args.out).iterdir()):
            raise ValueError('Report output directory must be empty; use a unique run directory')
        d=read(args.input)
        gate=validate(d)
        if args.command=="validate":
            write(args.out,gate)
            return 2 if gate["errors"] else 0
        if gate["errors"]:
            raise ValueError("validation blocked: "+"; ".join(gate["errors"]))
        if args.command in ("fundamentals","technical","valuation"):
            fn=globals()[args.command]
            write(args.out,{**envelope(d,fn(d),args.command,gate),"validation":gate})
        elif args.command=="valuation-metrics":
            from valuation_metrics import calculate
            write(args.out,{**envelope(d,calculate(d),args.command,gate),"validation":gate})
        elif args.command=="advanced-analysis":
            from advanced_analysis import calculate
            write(args.out,{**envelope(d,calculate(d),args.command,gate),"validation":gate})
        elif args.command=="financial-health":
            from financial_health import calculate
            write(args.out,{**envelope(d,calculate(d),args.command,gate),"validation":gate})
        elif args.command=="dividends":
            from dividend_metrics import calculate
            write(args.out,{**envelope(d,calculate(d),args.command,gate),"validation":gate})
        elif args.command=="competitive":
            from competitive_metrics import calculate
            write(args.out,{**envelope(d,calculate(d),args.command,gate),"validation":gate})
        elif args.command=="run":
            out=Path(args.out)
            write(out/"validation.json",gate)
            for name in ("fundamentals","technical","valuation"):
                write(out/(name+".json"),envelope(d,globals()[name](d),name,gate))
            from valuation_metrics import calculate
            write(out/"valuation-metrics.json",envelope(d,calculate(d),"valuation-metrics",gate))
            from dividend_metrics import calculate as dividends
            write(out/"dividends.json",envelope(d,dividends(d),"dividends",gate))
            from financial_health import calculate as health
            write(out/"financial-health.json",envelope(d,health(d),"financial-health",gate))
            from quantitative_report import calculate as quant_calculate
            write(out/"quantitative.json",envelope(d,quant_calculate(d),"quantitative",gate))
            from competitive_metrics import calculate as competitive
            write(out/"competitive.json",envelope(d,competitive(d),"competitive",gate))
            from advanced_analysis import calculate as advanced
            write(out/"advanced-analysis.json",envelope(d,advanced(d),"advanced-analysis",gate))
        else:
            from render import charts, reports
            if args.command=="charts":
                manifest=charts(d,Path(args.out))
            else:
                manifest=reports(d,Path(args.out),args.formats.split(","),read(args.ledger) if args.ledger else None)
            write(Path(args.out)/"manifest.json",{"validation":gate,**manifest})
            if manifest["errors"]:
                print("ERROR: report or chart generation blocked; inspect local manifest",file=sys.stderr)
                return 2
        return 0
    except (ValueError, OSError, ImportError, OverflowError, TypeError, KeyError) as exc:
        print("ERROR: research execution blocked ("+type(exc).__name__+")",file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
