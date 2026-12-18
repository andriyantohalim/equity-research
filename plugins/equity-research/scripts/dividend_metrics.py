"""Deterministic supplemental dividend research; never produces a rating."""
import datetime as dt
import math
from numeric_guard import bounded

# Bounded domain shared with the other screens: finite and abs(x) <= 1e100.
_num = bounded


def _date(x):
    if not isinstance(x, str):
        raise ValueError("expected ISO date")
    v = dt.date.fromisoformat(x)
    if v.isoformat() != x or v.year < 1900:
        raise ValueError("expected YYYY-MM-DD (1900 or later)")
    return v


def _ratio(n, d):
    if not _num(n) or not _num(d) or d <= 0:
        return None
    try:
        v = n / d
        return v if math.isfinite(v) else None
    except OverflowError:
        return None


def _prior_year(day):
    try:
        return day.replace(year=day.year - 1)
    except ValueError:
        return day.replace(year=day.year - 1, day=28)


def validate_inputs(d):
    if "dividend_analysis" not in d:
        return []
    x = d["dividend_analysis"]
    errors = []
    known = {s["id"] for s in d["sources"]}
    def require(ok, msg):
        if not ok:
            errors.append("dividend_analysis: " + msg)
    def refs(row):
        ids = row.get("source_ids")
        require(isinstance(ids, list) and bool(ids) and all(isinstance(i, str) and i in known for i in ids) and len(set(ids))==len(ids), "known source_ids required")
    def note(row):
        require(isinstance(row.get("basis_note"), str) and bool(row["basis_note"].strip()), "basis_note required")
    def avail(row):
        require(_date(row["available_on"]) <= asof, "future availability")
    def obj(row):
        if not isinstance(row, dict):
            raise ValueError("expected object")
        refs(row)
        return row
    def nonneg(row, key, required=False):
        v = row.get(key)
        require((not required and v is None) or (_num(v) and v >= 0), "invalid " + key)
    def rows(key, limit):
        v = x.get(key, [])
        if not isinstance(v, list) or len(v) > limit:
            raise ValueError("invalid " + key)
        return v
    try:
        asof = _date(d["as_of"])
        obj(x)
        note(x)
        avail(x)
        require(x.get("currency") == d["security"]["currency"], "currency mismatch")
        require(x.get("share_basis") == "split_adjusted_to_as_of", "verified common-share split adjustment required")
        require(x.get("sector_basis") in ("operating_company", "bank", "insurer", "reit", "other"), "invalid sector basis")
        require(x.get("coverage_status") in ("complete", "partial"), "invalid coverage status")
        start, end = _date(x["coverage_start"]), _date(x["coverage_end"])
        require(start <= end <= asof and end.year-start.year <= 100, "invalid or excessive coverage interval")
        require("events" in x, "explicit events array required, even if empty")
        seen = set()
        for r in rows("events", 5000):
            obj(r)
            avail(r)
            day = _date(r["ex_date"])
            require(start <= day <= end and day <= asof, "event outside coverage")
            require(r.get("kind") in ("regular", "special"), "invalid distribution kind")
            key = (day, r.get("kind"))
            require(key not in seen, "duplicate ex-date/kind; reconcile before import")
            seen.add(key)
            nonneg(r, "dps", True)
            require(_num(r.get("dps")) and r["dps"] > 0, "event DPS must be positive")
            if r.get("payment_date") is not None:
                require(_date(r["payment_date"]) >= day, "payment precedes ex-date")
        seen = set()
        for r in rows("capital", 100):
            obj(r)
            note(r)
            avail(r)
            a, b = _date(r["period_start"]), _date(r["period_end"])
            require(350 <= (b-a).days+1 <= 380 and b <= _date(r["available_on"]), "capital requires comparable annual or TTM period")
            require(r.get("period_type") in ("annual", "ttm"), "invalid capital period type")
            key = (r.get("period_type"), b)
            require(key not in seen, "duplicate capital period")
            seen.add(key)
            for k in ("common_dividends_paid", "capex", "repurchases", "issuance", "distributable_income", "regulatory_capital_ratio"):
                nonneg(r, k)
            for k in ("common_net_income", "cfo"):
                require(r.get(k) is None or _num(r[k]), "invalid " + k)
        require(sum(r.get("period_type") == "ttm" for r in x.get("capital", [])) <= 1, "at most one TTM capital row")
        if "forward" in x:
            r = obj(x["forward"])
            note(r)
            avail(r)
            nonneg(r, "annual_regular_dps", True)
            require(r.get("method") in ("announced_annual", "annualized_latest_regular"), "invalid forward method")
        if "current_shares" in x:
            r = obj(x["current_shares"])
            avail(r)
            require(_date(r["date"]) <= _date(r["available_on"]), "share count date after availability")
            require(_num(r.get("shares")) and r["shares"] > 0, "positive current common shares required")
        seen = set()
        for r in rows("stress", 4):
            obj(r)
            note(r)
            avail(r)
            require(x.get("sector_basis") == "operating_company", "FCF stress unsupported for this sector")
            require(r.get("name") in ("bull", "base", "bear", "severe_bear") and r.get("name") not in seen, "invalid/duplicate stress name")
            seen.add(r.get("name"))
            require(_num(r.get("fcf")), "invalid stress FCF")
            nonneg(r, "common_dividends", True)
        if "ddm" in x:
            r = obj(x["ddm"])
            note(r)
            avail(r)
            k, g = r.get("cost_of_equity"), r.get("terminal_growth")
            require(_num(k) and _num(g) and 0 < k <= 1 and -1 < g < k and k-g >= 1e-6, "invalid DDM rates")
            require(r.get("method") in ("gordon", "multi_stage"), "invalid DDM method")
            if r.get("method") == "gordon":
                require(_num(r.get("next_dps")) and r["next_dps"] > 0 and "forecast_dps" not in r, "Gordon requires positive next DPS only")
            else:
                v = r.get("forecast_dps")
                require(isinstance(v, list) and 1 <= len(v) <= 30 and all(_num(y) and y > 0 for y in v) and "next_dps" not in r, "multi-stage requires positive explicit DPS forecast only")
            require(any(e.get("kind") == "regular" and _date(e["ex_date"]) > _prior_year(asof) for e in x.get("events", [])) or x.get("forward", {}).get("annual_regular_dps", 0) > 0, "DDM requires evidence of current regular dividend")
    except (ValueError, TypeError, KeyError, AttributeError, OverflowError) as exc:
        errors.append("dividend_analysis: invalid structure or date: " + str(exc))
    return errors


def ddm_value(row, k=None, g=None):
    k = row["cost_of_equity"] if k is None else k
    g = row["terminal_growth"] if g is None else g
    if not (0 < k <= 1 and -1 < g < k and k-g >= 1e-6):
        return None
    if row["method"] == "gordon":
        return row["next_dps"] / (k-g)
    flows = row["forecast_dps"]
    return sum(v/(1+k)**i for i,v in enumerate(flows, 1)) + flows[-1]*(1+g)/(k-g)/(1+k)**len(flows)


def calculate(d):
    """Call after structural validation. Missing data stays null; no estimated rating."""
    if "dividend_analysis" not in d:
        return {"status":"unavailable", "reason":"No sourced dividend dataset supplied.", "history":[], "capital":[], "stress":[], "ddm":None}
    errors = validate_inputs(d)
    if errors:
        raise ValueError("; ".join(errors))
    x = d["dividend_analysis"]
    asof = _date(d["as_of"])
    start, end = _date(x["coverage_start"]), _date(x["coverage_end"])
    events = x.get("events", [])
    complete = x["coverage_status"] == "complete"
    def covered(a,b):
        return complete and start <= a <= b <= end
    def sums(a,b):
        return {k:sum(r["dps"] for r in events if r["kind"] == k and a <= _date(r["ex_date"]) <= b) for k in ("regular","special")}
    ttm_start = _prior_year(asof)+dt.timedelta(days=1)
    ttm = sums(ttm_start,asof) if covered(ttm_start,asof) else {"regular":None,"special":None}
    price = d["prices"][-1] if d.get("prices") and d["price_basis"] == "raw" else None
    # Price is a dated raw reference, not an independently verified session attestation.
    if price and not 0 <= (asof-_date(price["date"])).days <= 4:
        price = None
    close = price["close"] if price else None
    forward = x.get("forward", {}).get("annual_regular_dps")
    history = []
    for year in range(start.year, end.year+1):
        a,b = dt.date(year,1,1),dt.date(year,12,31)
        if covered(a,b):
            v=sums(a,b)
            history.append({"year":year,"regular_dps":v["regular"],"special_dps":v["special"]})
    by_year = {r["year"]:r["regular_dps"] for r in history}
    last_year = asof.year-1 if asof.month != 12 or asof.day != 31 else asof.year
    growth = {}
    for n in (1,3,5,10):
        a,b = by_year.get(last_year-n),by_year.get(last_year)
        ratio=_ratio(b,a)
        growth[str(n)] = ratio**(1/n)-1 if ratio is not None and b > 0 and all(y in by_year for y in range(last_year-n,last_year+1)) else None
    cuts = [y for y in sorted(by_year) if y-1 in by_year and by_year[y] < by_year[y-1]]
    payment_streak, increase_streak = 0,0
    y=last_year
    while by_year.get(y,0)>0:
        payment_streak+=1
        y-=1
    y=last_year
    while y in by_year and y-1 in by_year and by_year[y-1]>0 and by_year[y]>by_year[y-1]:
        increase_streak+=1
        y-=1
    capital=[]
    sector=x["sector_basis"]
    shares=x.get("current_shares",{})
    market_cap=close*shares["shares"] if close is not None and shares.get("date")==price["date"] else None
    regular_yield=_ratio(ttm["regular"],close)
    total_dps=ttm["regular"]+ttm["special"] if ttm["regular"] is not None else None
    total_yield=_ratio(total_dps,close)
    for r in sorted(x.get("capital",[]), key=lambda z:(z["period_end"],z["period_type"])):
        paid=r.get("common_dividends_paid")
        fcf=r["cfo"]-r["capex"] if sector=="operating_company" and _num(r.get("cfo")) and _num(r.get("capex")) else None
        net=r["repurchases"]-r["issuance"] if _num(r.get("repurchases")) and _num(r.get("issuance")) else None
        # Match the TTM ending at as_of; net buyback yield uses same market-cap denominator.
        buyback=_ratio(net,market_cap) if r["period_type"]=="ttm" and r["period_end"]==d["as_of"] else None
        capital_yield=_ratio(paid,market_cap) if buyback is not None else None
        capital.append({"period_type":r["period_type"],"period_end":r["period_end"],"source_ids":r["source_ids"],
                        "common_dividends_paid":paid,"fcf":fcf,"earnings_payout":_ratio(paid,r.get("common_net_income")),
                        "fcf_payout":_ratio(paid,fcf),"fcf_coverage":_ratio(fcf,paid),
                        "cash_shortfall":(max(0,paid-fcf) if paid>0 else 0) if paid is not None and fcf is not None else None,
                        "distributable_income_payout":_ratio(paid,r.get("distributable_income")) if sector=="reit" else None,
                        "regulatory_capital_ratio":r.get("regulatory_capital_ratio") if sector in ("bank","insurer") else None,
                        "net_buybacks":net,"net_buyback_yield":buyback,
                        "cash_dividend_yield":capital_yield,
                        "shareholder_yield":capital_yield+buyback if capital_yield is not None else None})
    stress=[]
    for r in x.get("stress",[]):
        paid,fcf=r["common_dividends"],r["fcf"]
        stress.append({"name":r["name"],"fcf":fcf,"common_dividends":paid,"fcf_payout":_ratio(paid,fcf),
                       "coverage":_ratio(fcf,paid),"cash_shortfall":max(0,paid-fcf) if paid>0 else 0,
                       "basis_note":r["basis_note"],"source_ids":r["source_ids"]})
    ddm=None
    if "ddm" in x:
        r=x["ddm"]
        k,g=r["cost_of_equity"],r["terminal_growth"]
        ddm={"method":r["method"],"fair_value_per_share":ddm_value(r),"cost_of_equity":k,"terminal_growth":g,
             "basis_note":r["basis_note"],"source_ids":r["source_ids"],
             "sensitivity":[{"cost_of_equity":k+a,"terminal_growth":g+b,"value":ddm_value(r,k+a,g+b)} for a in (-.01,0,.01) for b in (-.01,0,.01)]}
    ids=sorted(set(x["source_ids"]+[sid for r in events for sid in r["source_ids"]]+([price["source_id"]] if price else [])+x.get("forward",{}).get("source_ids",[])+shares.get("source_ids",[])))
    return {"status":"complete_ttm" if ttm["regular"] is not None else "partial",
            "source_ids":ids,"sector_basis":sector,"coverage_start":x["coverage_start"],"coverage_end":x["coverage_end"],
            "ttm_start":ttm_start.isoformat(),"ttm_end":d["as_of"],"ttm_regular_dps":ttm["regular"],"ttm_special_dps":ttm["special"],
            "ttm_regular_yield":regular_yield,"ttm_total_yield":total_yield,"indicated_forward_dps":forward,"indicated_forward_yield":_ratio(forward,close),
            "price":close,"price_date":price["date"] if price else None,"market_cap":market_cap,
            "history":history,"growth_cagr":growth,"growth_end_year":last_year,"cut_years":cuts,
            "payment_streak_years":payment_streak if last_year in by_year else None,
            "increase_streak_years":increase_streak if last_year in by_year else None,
            "capital":capital,"stress":stress,"ddm":ddm,
            "limitations":["Ex-date based, gross common cash dividends; special dividends excluded from growth and forward yield.",
                           "History and streaks are bounded by verified complete calendar-year coverage.",
                           "Shareholder yield uses matched TTM cash dividends plus net buybacks over dated market cap, not total return.",
                           "FCF payout and stress are operating-company measures; negative/zero denominators are unavailable.",
                           "DDM is a conditional supplementary estimate, never a rating or predicted return."]}
