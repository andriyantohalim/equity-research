"""Deterministic host-native inline chart blocks from validated research data.

Reads a validated research snapshot, reuses the existing deterministic
calculators and emits chart-ready JSON for hosts that render an inline chart
block in chat (for example GitHub Copilot). It never retrieves market data,
never invents values and never changes NO_RATING or the research-only boundary.
"""
import argparse
import json
import math
import sys
from pathlib import Path

MAX_ROWS = 2000
MAX_FILE_BYTES = 50_000_000

CHART_TYPES = (
    "Bar Chart", "Grouped Bar Chart", "Stacked Bar Chart", "Line Chart", "Area Chart",
    "Scatter Plot", "Pie Chart", "Histogram", "Heatmap", "Boxplot", "Bullet Chart",
    "Waterfall Chart", "Lollipop Chart", "Bump Chart", "Slope Chart", "Calendar Heatmap",
    "Table",
)
SEMANTIC_TYPES = (
    "Date", "DateTime", "Year", "Quarter", "Month", "YearMonth", "Amount", "Price",
    "Quantity", "Count", "Percentage", "PercentageChange", "Profit", "Rank", "Score",
    "Region", "Category", "Name", "Status",
)
ENCODINGS = ("x", "y", "color", "group", "size", "goal")

# Primary charts emitted when no --chart selection is supplied.
PRIMARY = {
    "technical": ("price-trend", "rsi", "macd"),
    "risk": ("drawdown", "volatility"),
    "fundamentals": ("annual-earnings-cash", "margins-trend"),
    "valuation": ("dcf-scenarios", "dcf-forecast"),
    "dividend": ("dividend-history",),
    "earnings": ("earnings-actual-vs-consensus",),
    "segments": ("segment-revenue",),
    "competitive": ("competitive-peer-bars",),
    "macro": ("macro-series",),
}
AVAILABLE = {
    "technical": ("price-trend", "rsi", "macd", "volume", "drawdown", "volatility"),
    "risk": ("drawdown", "volatility"),
    "fundamentals": ("annual-earnings-cash", "margins-trend", "quarterly-revenue"),
    "valuation": ("dcf-scenarios", "dcf-forecast"),
    "dividend": ("dividend-history",),
    "earnings": ("earnings-actual-vs-consensus",),
    "segments": ("segment-revenue",),
    "competitive": ("competitive-peer-bars",),
    "macro": ("macro-series",),
}
COMMANDS = tuple(PRIMARY) + ("all",)

PRICE_BASIS = {
    "raw": "Raw unadjusted",
    "split_adjusted": "Split-adjusted",
    "total_return_adjusted": "Total-return-adjusted (synthetic price history)",
}


def number(value):
    """Finite, bounded real number; booleans and non-numeric values rejected."""
    if type(value) not in (int, float):
        return None
    try:
        if not math.isfinite(value) or abs(value) > 1e100:
            return None
    except OverflowError:
        return None
    return value


def rounded(value, digits=4):
    v = number(value)
    return None if v is None else round(float(v), digits)


def scaled(values):
    """Compact currency divisor and suffix; display scaling never edits stored data."""
    max_abs = max((abs(v) for v in values if number(v) is not None), default=0)
    for factor, suffix in ((1e12, "tn"), (1e9, "bn"), (1e6, "m"), (1e3, "k")):
        if max_abs >= factor:
            return factor, suffix
    return 1, ""


def sources(ids):
    unique = sorted({x for x in ids if isinstance(x, str) and x})
    if not unique:
        return "no source IDs"
    if len(unique) <= 3:
        return "sources: " + ", ".join(unique)
    return f"sources: {len(unique)} indexed records"


def _security(d):
    return d.get("security") if isinstance(d.get("security"), dict) else {}


def _ticker(d):
    ticker = _security(d).get("ticker")
    return ticker if isinstance(ticker, str) and ticker else "security"


def _currency(d):
    currency = _security(d).get("currency")
    return currency if isinstance(currency, str) and currency else "currency"


def _unit(currency, suffix=""):
    return currency + (" " + suffix if suffix else "")


def _prefix(d):
    return "SYNTHETIC | " if d.get("synthetic") else ""


def _joined(names):
    names = list(names)
    if len(names) <= 1:
        return "".join(names)
    return ", ".join(names[:-1]) + " and " + names[-1]


def _take(rows, sessions, fields=1):
    limit = max(1, min(sessions, MAX_ROWS // max(1, fields)))
    return rows[-limit:] if len(rows) > limit else list(rows)


def validate_spec(spec):
    """Validate the inline chart contract; raises ValueError on any mismatch."""
    if not isinstance(spec, dict) or not {"data", "semantic_types", "chart_spec"} <= set(spec):
        raise ValueError("Chart spec requires data, semantic_types and chart_spec")
    if set(spec) - {"data", "semantic_types", "chart_spec", "interaction_spec"}:
        raise ValueError("Unexpected chart spec fields")
    data = spec["data"]
    if not isinstance(data, dict) or set(data) != {"values"}:
        raise ValueError("Chart data must contain inline values only")
    values = data["values"]
    if not isinstance(values, list) or not 1 <= len(values) <= MAX_ROWS:
        raise ValueError("Invalid chart row count")
    fields = set()
    for row in values:
        if not isinstance(row, dict) or not row:
            raise ValueError("Chart rows must be non-empty objects")
        for key, value in row.items():
            if not isinstance(key, str) or not key:
                raise ValueError("Chart row keys must be strings")
            if isinstance(value, str):
                if not value.strip():
                    raise ValueError("Chart text values must not be empty")
            elif type(value) is bool:
                pass
            elif number(value) is None:
                raise ValueError("Chart values must be finite numbers or text")
            fields.add(key)
    semantic = spec["semantic_types"]
    if not isinstance(semantic, dict) or set(semantic) - fields:
        raise ValueError("Semantic types must reference chart fields")
    if any(t not in SEMANTIC_TYPES for t in semantic.values()):
        raise ValueError("Unsupported semantic type")
    chart = spec["chart_spec"]
    if not isinstance(chart, dict) or set(chart) - {"chartType", "title", "subtitle", "encodings", "chartProperties"}:
        raise ValueError("Unexpected chart_spec fields")
    if chart.get("chartType") not in CHART_TYPES:
        raise ValueError("Unsupported chart type")
    for key in ("title", "subtitle"):
        if not isinstance(chart.get(key), str) or not chart[key].strip():
            raise ValueError("Chart requires a non-empty title and subtitle")
    encodings = chart.get("encodings")
    if not isinstance(encodings, dict):
        raise TypeError("Chart encodings required")
    if set(encodings) - set(ENCODINGS):
        raise ValueError("Unsupported encoding channel")
    for target in encodings.values():
        targets = target if isinstance(target, list) else [target]
        if not targets or any(not isinstance(x, str) or not x for x in targets):
            raise ValueError("Invalid encoding target")
        if set(targets) - fields:
            raise ValueError("Encoding refers to a missing field")
    chart_type = chart["chartType"]
    if chart_type == "Table":
        if encodings:
            raise ValueError("Table chart requires empty encodings")
        return spec
    if chart_type == "Grouped Bar Chart" and not {"x", "y", "group"} <= set(encodings):
        raise ValueError("Grouped Bar Chart requires x, y and group encodings")
    if chart_type == "Stacked Bar Chart" and not {"x", "y", "color"} <= set(encodings):
        raise ValueError("Stacked Bar Chart requires x, y and color encodings")
    if chart_type == "Pie Chart" and not {"size", "color"} <= set(encodings):
        raise ValueError("Pie Chart requires size and color encodings")
    if chart_type == "Histogram" and "x" not in encodings:
        raise ValueError("Histogram requires an x encoding")
    if chart_type == "Bullet Chart" and not {"x", "y", "goal"} <= set(encodings):
        raise ValueError("Bullet Chart requires x, y and goal encodings")
    if chart_type not in ("Histogram", "Pie Chart", "Bullet Chart") and not {"x", "y"} <= set(encodings):
        raise ValueError("Chart requires x and y encodings")
    return spec


def make_spec(values, semantic_types, chart_type, title, subtitle, encodings):
    return validate_spec({
        "data": {"values": values},
        "semantic_types": semantic_types,
        "chart_spec": {"chartType": chart_type, "title": title, "subtitle": subtitle,
                       "encodings": encodings},
    })


def chart_fence(spec):
    validate_spec(spec)
    return "```chart\n" + json.dumps(spec, ensure_ascii=False) + "\n```"


def _price_trend_chart(d, rows, sessions, ticker, currency, basis, prefix):
    if len(rows) < 2:
        return None
    series = (("close", "Close"), ("sma20", "SMA20"), ("sma50", "SMA50"), ("sma200", "SMA200"))
    window = _take(rows, sessions)
    available = [(k, name) for k, name in series if any(number(r.get(k)) is not None for r in window)]
    if not available or available[0][0] != "close":
        return None
    window = _take(rows, sessions, len(available))
    if len(window) < 2:
        return None
    values = []
    for row in window:
        for key, name in available:
            price = rounded(row.get(key), 4)
            if price is not None:
                values.append({"date": row["date"], "series": name, "price": price})
    if len({row["date"] for row in values}) < 2:
        return None
    moving = [name.replace("SMA", "") for _, name in available if name != "Close"]
    if moving:
        heading = (f"{prefix}{ticker} daily close vs {'/'.join(moving)}-day moving "
                   f"average{'s' if len(moving) > 1 else ''}")
    else:
        heading = f"{prefix}{ticker} daily closing price"
    subtitle = (f"{basis} {currency}/share, last {len(window)} observed sessions through "
                f"{window[-1]['date']}; {sources(r.get('source_id') for r in window)}")
    return make_spec(values, {"date": "Date", "series": "Category", "price": "Price"},
                     "Line Chart", heading, subtitle,
                     {"x": "date", "y": "price", "color": "series"})


def _indicator_points(rows, sessions, field):
    window = _take(rows, sessions)
    points = [r for r in window if number(r.get(field)) is not None]
    return points if len(points) >= 2 else []


def _rsi_chart(indicators, sessions, ticker, prefix):
    points = _indicator_points(indicators, sessions, "rsi14")
    if not points:
        return None
    values = [{"date": r["date"], "rsi14": rounded(r["rsi14"], 2)} for r in points]
    subtitle = (f"Wilder RSI(14), 0-100 index, last {len(points)} observed sessions through "
                f"{points[-1]['date']}; {sources(r.get('source_id') for r in points)}")
    return make_spec(values, {"date": "Date", "rsi14": "Score"}, "Line Chart",
                     f"{prefix}{ticker} RSI(14) at {values[-1]['rsi14']:.1f}", subtitle,
                     {"x": "date", "y": "rsi14"})


def _macd_chart(indicators, sessions, ticker, currency, prefix):
    points = _indicator_points(indicators, sessions, "macd")
    if not points:
        return None
    values = []
    for row in points:
        entry = {"date": row["date"], "macd": rounded(row["macd"], 4)}
        signal = rounded(row.get("macd_signal"), 4)
        if signal is not None:
            entry["macd_signal"] = signal
        values.append(entry)
    semantic = {"date": "Date", "macd": "Quantity"}
    encodings = {"x": "date", "y": "macd"}
    if any("macd_signal" in row for row in values):
        semantic["macd_signal"] = "Quantity"
        encodings["y"] = ["macd", "macd_signal"]
    subtitle = (f"EMA(12) minus EMA(26) with a 9-session signal line, {currency}/share, last "
                f"{len(points)} observed sessions through {points[-1]['date']}; "
                f"{sources(r.get('source_id') for r in points)}")
    return make_spec(values, semantic, "Line Chart", f"{prefix}{ticker} MACD(12,26,9)",
                     subtitle, encodings)


def _volume_chart(indicators, sessions, ticker, basis, prefix):
    points = _indicator_points(indicators, sessions, "volume")
    if not points:
        return None
    values = [{"date": r["date"], "volume": rounded(r["volume"], 2)} for r in points]
    subtitle = (f"Shares traded per observed session, {basis}, last {len(points)} sessions "
                f"through {points[-1]['date']}; {sources(r.get('source_id') for r in points)}")
    return make_spec(values, {"date": "Date", "volume": "Quantity"}, "Bar Chart",
                     f"{prefix}{ticker} trading volume, last {len(points)} sessions",
                     subtitle, {"x": "date", "y": "volume"})


def _drawdown_chart(indicators, sessions, ticker, basis, prefix):
    points = _indicator_points(indicators, sessions, "drawdown")
    if not points:
        return None
    values = [{"date": r["date"], "drawdown_pct": rounded(r["drawdown"] * 100, 2)} for r in points]
    deepest = min(values, key=lambda r: r["drawdown_pct"])
    subtitle = (f"{basis} close, percent below the running peak, last {len(points)} observed "
                f"sessions through {points[-1]['date']}; {sources(r.get('source_id') for r in points)}")
    return make_spec(values, {"date": "Date", "drawdown_pct": "Percentage"}, "Area Chart",
                     f"{prefix}{ticker} drawdown, trough {deepest['drawdown_pct']:.1f}% on {deepest['date']}",
                     subtitle, {"x": "date", "y": "drawdown_pct"})


def _volatility_chart(indicators, sessions, ticker, prefix):
    points = _indicator_points(indicators, sessions, "volatility20_annualized")
    if not points:
        return None
    values = [{"date": r["date"], "volatility20_pct": rounded(r["volatility20_annualized"] * 100, 2)}
              for r in points]
    subtitle = ("Sample standard deviation of 20 daily returns annualized with sqrt(252), percent, "
                f"last {len(points)} observed sessions through {points[-1]['date']}; "
                f"{sources(r.get('source_id') for r in points)}")
    return make_spec(values, {"date": "Date", "volatility20_pct": "Percentage"}, "Line Chart",
                     f"{prefix}{ticker} 20-session annualized volatility, latest {values[-1]['volatility20_pct']:.1f}%",
                     subtitle, {"x": "date", "y": "volatility20_pct"})


def technical_charts(d, sessions=70):
    """Price and indicator charts from validated daily OHLCV; analytics run before slicing."""
    if type(sessions) is not int or sessions < 1:
        raise ValueError("sessions must be a positive integer")
    if not d.get("prices"):
        return []
    from research import technical
    indicators = technical(d)
    ticker, currency, prefix = _ticker(d), _currency(d), _prefix(d)
    basis = PRICE_BASIS.get(d.get("price_basis"), "Unspecified price basis")
    out = []
    for chart_id, spec in (
        ("price-trend", _price_trend_chart(d, indicators, sessions, ticker, currency, basis, prefix)),
        ("rsi", _rsi_chart(indicators, sessions, ticker, prefix)),
        ("macd", _macd_chart(indicators, sessions, ticker, currency, prefix)),
        ("volume", _volume_chart(indicators, sessions, ticker, basis, prefix)),
        ("drawdown", _drawdown_chart(indicators, sessions, ticker, basis, prefix)),
        ("volatility", _volatility_chart(indicators, sessions, ticker, prefix)),
    ):
        if spec is not None:
            out.append((chart_id, spec))
    return out


def risk_charts(d, sessions=126):
    """Drawdown and volatility views from the same validated indicator set."""
    wanted = {"drawdown", "volatility"}
    return [(chart_id, spec) for chart_id, spec in technical_charts(d, sessions=sessions)
            if chart_id in wanted]


def _period_rows(d, period_type):
    rows = d.get("financials")
    if not isinstance(rows, list):
        return []
    return [r for r in rows if isinstance(r, dict) and r.get("period_type") == period_type]


def _annual_earnings_cash(annual, periods, ticker, currency, prefix):
    rows = annual[-periods:] if periods and len(annual) > periods else annual
    groups = []
    for key, name in (("revenue", "Revenue"), ("net_income", "Net income"), ("fcf", "Free cash flow")):
        values = {}
        for row in rows:
            period = row.get("period_end")
            if not isinstance(period, str) or not period:
                continue
            if key == "fcf":
                cfo, capex = number(row.get("cfo")), number(row.get("capex"))
                value = cfo - capex if cfo is not None and capex is not None else None
            else:
                value = number(row.get(key))
            if value is not None:
                values[period] = value
        if values:
            groups.append((key, name, values))
    if not groups:
        return None
    factor, suffix = scaled([v for _, _, values in groups for v in values.values()])
    records = []
    for row in rows:
        period = row.get("period_end")
        for _, name, values in groups:
            if period in values:
                records.append({"period_end": period, "metric": name,
                                "value": rounded(values[period] / factor, 2)})
    if len({r["period_end"] for r in records}) < 2:
        return None
    labels = [name for _, name, _ in groups]
    labels = [labels[0]] + [n[0].lower() + n[1:] for n in labels[1:]]
    detail = [_unit(currency, suffix), "reported annual periods (period end)"]
    if any(key == "fcf" for key, _, _ in groups):
        detail.append("free cash flow = operating cash flow minus capex")
    subtitle = f"{', '.join(detail)}; {sources(r.get('source_id') for r in rows)}"
    semantic = {"period_end": "Date", "metric": "Category", "value": "Amount"}
    if len(groups) > 1:
        return make_spec(records, semantic, "Grouped Bar Chart",
                         f"{prefix}{ticker} {_joined(labels)} by fiscal period",
                         subtitle, {"x": "period_end", "y": "value", "group": "metric"})
    return make_spec(records, semantic, "Bar Chart",
                     f"{prefix}{ticker} {_joined(labels)} by fiscal period",
                     subtitle, {"x": "period_end", "y": "value"})


def _margins_trend(d, annual, periods, ticker, prefix):
    if len(annual) < 2:
        return None
    from research import fundamentals
    paired = list(zip(annual, fundamentals(d)))
    if periods and len(paired) > periods:
        paired = paired[-periods:]
    definitions = (("gross_margin", "Gross margin"), ("operating_margin", "Operating margin"),
                   ("net_margin", "Net margin"))
    series = []
    for key, name in definitions:
        values = {}
        for row, calc in paired:
            period, value = row.get("period_end"), number(calc.get(key))
            if isinstance(period, str) and period and value is not None:
                values[period] = value * 100
        if values:
            series.append((name, values))
    if not series:
        return None
    records = []
    for row, _ in paired:
        period = row.get("period_end")
        for name, values in series:
            if period in values:
                records.append({"period_end": period, "metric": name,
                                "margin_pct": rounded(values[period], 2)})
    if len({r["period_end"] for r in records}) < 2:
        return None
    labels = [name for name, _ in series]
    labels = [labels[0]] + [n[0].lower() + n[1:] for n in labels[1:]]
    subtitle = ("Percent of revenue, reported annual periods (period end), simplified conventions "
                f"per research contract; {sources(r.get('source_id') for r, _ in paired)}")
    return make_spec(records, {"period_end": "Date", "metric": "Category", "margin_pct": "Percentage"},
                     "Line Chart", f"{prefix}{ticker} {_joined(labels)} trend", subtitle,
                     {"x": "period_end", "y": "margin_pct", "color": "metric"})


def _quarterly_revenue(quarters, ticker, currency, prefix):
    raw = []
    for row in quarters[-8:]:
        period, value = row.get("period_end"), number(row.get("revenue"))
        if isinstance(period, str) and period and value is not None:
            raw.append((period, value, row))
    if len(raw) < 2:
        return None
    factor, suffix = scaled([v for _, v, _ in raw])
    records = [{"period_end": period, "revenue": rounded(value / factor, 2)} for period, value, _ in raw]
    subtitle = (f"{_unit(currency, suffix)}, standalone reported quarters (period end); "
                f"{sources(r.get('source_id') for _, _, r in raw)}")
    return make_spec(records, {"period_end": "Date", "revenue": "Amount"}, "Bar Chart",
                     f"{prefix}{ticker} quarterly revenue", subtitle,
                     {"x": "period_end", "y": "revenue"})


def fundamentals_charts(d, periods=5):
    """Annual earnings/cash, margin trend and optional quarterly revenue charts."""
    annual, quarters = _period_rows(d, "annual"), _period_rows(d, "quarter")
    ticker, currency, prefix = _ticker(d), _currency(d), _prefix(d)
    out = []
    if annual:
        for chart_id, spec in (
            ("annual-earnings-cash", _annual_earnings_cash(annual, periods, ticker, currency, prefix)),
            ("margins-trend", _margins_trend(d, annual, periods, ticker, prefix)),
        ):
            if spec is not None:
                out.append((chart_id, spec))
    if quarters:
        spec = _quarterly_revenue(quarters, ticker, currency, prefix)
        if spec is not None:
            out.append(("quarterly-revenue", spec))
    return out


def _valuation_scenarios(scenarios, ticker, currency, prefix):
    rows = [s for s in scenarios if isinstance(s, dict) and isinstance(s.get("name"), str)
            and number(s.get("per_share")) is not None]
    if len(rows) < 2:
        return None
    records = [{"scenario": s["name"], "per_share": rounded(s["per_share"], 2)} for s in rows]
    cited = [sid for s in rows for sid in (s.get("source_ids") or [])]
    return make_spec(records, {"scenario": "Category", "per_share": "Price"}, "Bar Chart",
                     f"{prefix}{ticker} conditional DCF value per share by scenario",
                     f"{currency}/share, researcher-estimated model output (not a target price); "
                     f"{sources(cited)}",
                     {"x": "scenario", "y": "per_share"})


def _valuation_forecast(scenarios, ticker, currency, prefix):
    chosen = next((s for s in scenarios if isinstance(s, dict) and s.get("name") == "base"), None)
    if chosen is None:
        chosen = next((s for s in scenarios if isinstance(s, dict) and s.get("name")), None)
    if chosen is None:
        return None
    flows = [v for v in (number(f.get("fcff")) if isinstance(f, dict) else None
                         for f in (chosen.get("forecast") or [])) if v is not None]
    if len(flows) < 2:
        return None
    factor, suffix = scaled(flows)
    records = [{"forecast_year": f"Year {i}", "fcff": rounded(v / factor, 2)}
               for i, v in enumerate(flows, 1)]
    return make_spec(records, {"forecast_year": "Category", "fcff": "Amount"}, "Bar Chart",
                     f"{prefix}{ticker} {chosen['name']} scenario FCFF forecast",
                     f"{_unit(currency, suffix)}, researcher-estimated annual forecast FCFF "
                     f"(not reported results); {sources(chosen.get('source_ids') or [])}",
                     {"x": "forecast_year", "y": "fcff"})


def valuation_charts(d):
    """Scenario value per share and base-case FCFF forecast from the validated DCF inputs."""
    if not d.get("valuation"):
        return []
    from research import valuation
    scenarios = valuation({**d, "prices": d.get("prices") or [], "price_basis": d.get("price_basis", "raw")})
    ticker, currency, prefix = _ticker(d), _currency(d), _prefix(d)
    out = []
    for chart_id, spec in (
        ("dcf-scenarios", _valuation_scenarios(scenarios, ticker, currency, prefix)),
        ("dcf-forecast", _valuation_forecast(scenarios, ticker, currency, prefix)),
    ):
        if spec is not None:
            out.append((chart_id, spec))
    return out


def dividend_charts(d):
    """Calendar-year declared DPS history from a validated dividend dataset."""
    if "dividend_analysis" not in d:
        return []
    from dividend_metrics import calculate
    try:
        result = calculate(d)
    except ValueError:
        return []
    history = [r for r in (result.get("history") or []) if isinstance(r, dict)
               and number(r.get("year")) is not None and number(r.get("regular_dps")) is not None]
    history = history[-10:]
    if len(history) < 2:
        return []
    ticker, currency, prefix = _ticker(d), _currency(d), _prefix(d)
    cited = (d.get("dividend_analysis") or {}).get("source_ids") or []
    special = [r for r in history if number(r.get("special_dps")) not in (None, 0)]
    if special:
        records = []
        for row in history:
            records.append({"year": row["year"], "kind": "Regular", "dps": rounded(row["regular_dps"], 4)})
            if number(row.get("special_dps")) is not None:
                records.append({"year": row["year"], "kind": "Special", "dps": rounded(row["special_dps"], 4)})
        return [("dividend-history", make_spec(
            records, {"year": "Year", "kind": "Category", "dps": "Price"}, "Stacked Bar Chart",
            f"{prefix}{ticker} declared dividends per share by calendar year",
            f"{currency}/share, calendar-year regular and special distributions from covered years "
            f"only; {sources(cited)}", {"x": "year", "y": "dps", "color": "kind"}))]
    records = [{"year": row["year"], "regular_dps": rounded(row["regular_dps"], 4)} for row in history]
    return [("dividend-history", make_spec(
        records, {"year": "Year", "regular_dps": "Price"}, "Bar Chart",
        f"{prefix}{ticker} declared regular dividends per share by calendar year",
        f"{currency}/share, calendar-year regular distributions from covered years only; "
        f"{sources(cited)}", {"x": "year", "y": "regular_dps"}))]


def earnings_charts(d):
    """Reported actual vs pre-release consensus for one comparable basis."""
    rows = d.get("earnings_consensus")
    if not isinstance(rows, list) or not rows:
        return []
    usable = [r for r in rows if isinstance(r, dict) and isinstance(r.get("period_end"), str)
              and r["period_end"] and (number(r.get("actual")) is not None
                                       or number(r.get("consensus")) is not None)]
    metrics = sorted({r.get("metric") for r in usable if isinstance(r.get("metric"), str) and r["metric"]})
    if not usable or not metrics:
        return []
    counts = {m: sum(1 for r in usable if r.get("metric") == m) for m in metrics}
    metric = "eps" if "eps" in metrics else max(metrics, key=lambda m: (counts[m], m))
    chosen = sorted([r for r in usable if r.get("metric") == metric],
                    key=lambda r: (r["period_end"], str(r.get("released_on") or ""), str(r.get("id") or "")))
    latest = chosen[-1]
    basis = latest.get("basis")
    currency = latest.get("currency") if isinstance(latest.get("currency"), str) else _currency(d)
    same = [r for r in chosen if r.get("basis") == basis
            and (r.get("currency") if isinstance(r.get("currency"), str) else _currency(d)) == currency]
    by_period = {}
    for row in same:
        by_period[row["period_end"]] = row
    selected = [by_period[key] for key in sorted(by_period)][-8:]
    raw = []
    for row in selected:
        for key, label in (("actual", "Reported actual"), ("consensus", "Pre-release consensus")):
            value = number(row.get(key))
            if value is not None:
                raw.append((row["period_end"], label, value, row))
    if len({p for p, _, _, _ in raw}) < 2:
        return []
    factor, suffix = scaled([v for _, _, v, _ in raw])
    records = [{"period_end": p, "kind": kind, "value": rounded(v / factor, 2)} for p, kind, v, _ in raw]
    detail = _unit(currency, suffix) + (" per share" if metric == "eps" else "")
    note = f", {basis}" if isinstance(basis, str) and basis else ""
    cited = [sid for _, _, _, row in raw for sid in (row.get("source_ids") or [])]
    subtitle = (f"{detail}{note}, reported periods (period end); compared only on matching basis "
                f"and currency; {sources(cited)}")
    return [("earnings-actual-vs-consensus", make_spec(
        records, {"period_end": "Date", "kind": "Category", "value": "Amount"}, "Grouped Bar Chart",
        f"{_prefix(d)}{_ticker(d)} reported vs pre-release consensus {metric.upper()}",
        subtitle, {"x": "period_end", "y": "value", "group": "kind"}))]


def segment_charts(d):
    """Latest unambiguous reported revenue by business segment."""
    rows = [r for r in (d.get("business_segments") or []) if isinstance(r, dict)]
    dimensions = sorted({r.get("dimension") for r in rows
                         if isinstance(r.get("dimension"), str) and r["dimension"]})
    if not dimensions:
        return []
    dimension = "business" if "business" in dimensions else dimensions[0]
    scoped = [r for r in rows if r.get("dimension") == dimension and isinstance(r.get("period_end"), str)]
    if not scoped:
        return []
    latest = max(r["period_end"] for r in scoped)
    current = [r for r in scoped if r["period_end"] == latest]
    types = sorted({r.get("period_type") for r in current if isinstance(r.get("period_type"), str)})
    if len(types) > 1:
        chosen = "annual" if "annual" in types else types[0]
        current = [r for r in current if r.get("period_type") == chosen]
    segments = []
    for row in sorted(current, key=lambda r: str(r.get("segment"))):
        value, name = number(row.get("revenue")), row.get("segment")
        if isinstance(name, str) and name and value is not None:
            segments.append((name, value, row))
    if len(segments) < 2:
        return []
    factor, suffix = scaled([v for _, v, _ in segments])
    records = [{"segment": name, "revenue": rounded(v / factor, 2)} for name, v, _ in segments]
    period_type = current[0].get("period_type") if isinstance(current[0].get("period_type"), str) else "reported"
    cited = [sid for _, _, row in segments for sid in (row.get("source_ids") or [])]
    subtitle = (f"{_unit(_currency(d), suffix)}, reported {period_type} period ending {latest}; "
                f"{sources(cited)}")
    return [("segment-revenue", make_spec(
        records, {"segment": "Category", "revenue": "Amount"}, "Bar Chart",
        f"{_prefix(d)}{_ticker(d)} revenue by {dimension} segment, period ending {latest}",
        subtitle, {"x": "segment", "y": "revenue"}))]


def competitive_charts(d):
    """One descriptive peer bar chart for the latest unambiguous comparable metric."""
    if not isinstance(d.get("competitive_analysis"), dict):
        return []
    from competitive_metrics import AMOUNTS, RATIOS, calculate
    try:
        result = calculate(d)
    except ValueError:
        return []
    groups = [g for g in result.get("groups", []) if isinstance(g, dict)
              and number(g.get("subject_value")) is not None
              and type(g.get("peer_count")) is int and g["peer_count"] >= 3]
    latest = {}
    for metric in sorted({g.get("metric") for g in groups if isinstance(g.get("metric"), str)}):
        candidates = [g for g in groups if g.get("metric") == metric and isinstance(g.get("period_end"), str)]
        if not candidates:
            continue
        period = max(g["period_end"] for g in candidates)
        current = [g for g in candidates if g["period_end"] == period]
        if len(current) == 1:
            latest[metric] = current[0]
    metric = next((m for m in ("operating_margin", "revenue_growth", "roic", "fcf_margin", "pe", "rd_intensity")
                   if m in latest), None)
    if metric is None:
        return []
    group = latest[metric]
    rows = [(r.get("ticker"), number(r.get("value")))
            for r in (group.get("observations") or []) if isinstance(r, dict)]
    rows = [(ticker, value) for ticker, value in rows if isinstance(ticker, str) and ticker and value is not None]
    if len(rows) < 2:
        return []
    currency = group.get("currency") if isinstance(group.get("currency"), str) else "NA"
    if metric in RATIOS:
        numbers, unit, semantic = [v * 100 for _, v in rows], "%", "Percentage"
    elif metric in AMOUNTS:
        factor, suffix = scaled([v for _, v in rows])
        numbers, unit, semantic = [v / factor for _, v in rows], _unit(currency, suffix), "Amount"
    else:
        numbers, unit, semantic = [v for _, v in rows], "x", "Quantity"
    records = [{"ticker": ticker, "value": rounded(value, 2)} for (ticker, _), value in zip(rows, numbers)]
    basis = group.get("basis") if isinstance(group.get("basis"), str) else "reported basis"
    label = metric.replace("_", " ")
    subtitle = (f"{label.title()} ({unit}), {basis}, period ending {group.get('period_end')}; "
                f"descriptive peer comparison only, not a ranking or rating; "
                f"{sources(group.get('source_ids') or [])}")
    return [("competitive-peer-bars", make_spec(
        records, {"ticker": "Category", "value": semantic}, "Bar Chart",
        f"{_prefix(d)}{_ticker(d)} {label} vs selected peers, {group.get('period_end')}",
        subtitle, {"x": "ticker", "y": "value"}))]


def macro_charts(d):
    """Recent observed macro series; only identical units share one axis."""
    rows = [r for r in (d.get("macro_observations") or []) if isinstance(r, dict)]
    actual = [r for r in rows if r.get("kind") in (None, "actual")]
    if actual:
        rows = actual
    series = {}
    for row in rows:
        value, period = number(row.get("value")), row.get("period_end")
        indicator = row.get("indicator")
        if value is None or not isinstance(indicator, str) or not indicator or not isinstance(period, str):
            continue
        geography = row.get("geography") if isinstance(row.get("geography"), str) else ""
        unit = row.get("unit") if isinstance(row.get("unit"), str) else ""
        series.setdefault((indicator, geography, unit), {}).setdefault(period, (value, row))
    eligible = sorted([(key, points) for key, points in series.items() if len(points) >= 2],
                      key=lambda item: (-len(item[1]), item[0]))
    if not eligible:
        return []
    unit = eligible[0][0][2]
    chosen, seen = [], set()
    for (indicator, geography, series_unit), points in eligible:
        if series_unit != unit:
            continue
        label = indicator + (f" ({geography})" if geography else "")
        if label in seen:
            continue
        seen.add(label)
        chosen.append((label, points))
        if len(chosen) == 2:
            break
    multi = len(chosen) > 1
    records, cited, longest = [], [], 0
    for label, points in chosen:
        periods = sorted(points)[-60:]
        longest = max(longest, len(periods))
        for period in periods:
            value, row = points[period]
            entry = {"period_end": period, "value": rounded(value, 4)}
            if multi:
                entry["series"] = label
            records.append(entry)
            cited.extend(row.get("source_ids") or [])
    if not records:
        return []
    semantic = {"period_end": "Date", "value": "Quantity"}
    encodings = {"x": "period_end", "y": "value"}
    if multi:
        semantic["series"] = "Category"
        encodings["color"] = "series"
    names = ", ".join(label for label, _ in chosen)
    subtitle = (f"Reported values in source units ({unit or 'as reported'}), latest {longest} "
                f"observations per series; {sources(cited)}")
    return [("macro-series", make_spec(
        records, semantic, "Line Chart", f"{_prefix(d)}Macro indicators: {names}", subtitle, encodings))]


BUILDERS = {
    "technical": technical_charts,
    "risk": risk_charts,
    "fundamentals": lambda d, sessions: fundamentals_charts(d),
    "valuation": lambda d, sessions: valuation_charts(d),
    "dividend": lambda d, sessions: dividend_charts(d),
    "earnings": lambda d, sessions: earnings_charts(d),
    "segments": lambda d, sessions: segment_charts(d),
    "competitive": lambda d, sessions: competitive_charts(d),
    "macro": lambda d, sessions: macro_charts(d),
}
ORDER = ("technical", "risk", "fundamentals", "valuation", "dividend", "earnings",
         "segments", "competitive", "macro")


def charts_for(d, command="all", sessions=70, selected=None):
    """Return ordered (chart_id, spec) pairs; selected ids must be available."""
    if command not in COMMANDS:
        raise ValueError("Unsupported command")
    names = ORDER if command == "all" else (command,)
    built, order = {}, []
    for name in names:
        for chart_id, spec in BUILDERS[name](d, sessions):
            if chart_id not in built:
                built[chart_id] = spec
                order.append(chart_id)
    if selected:
        wanted = list(selected)
        missing = [chart_id for chart_id in wanted if chart_id not in built]
        if missing:
            raise ValueError("Unavailable chart: " + ", ".join(missing))
        return [(chart_id, built[chart_id]) for chart_id in wanted]
    targets = PRIMARY[command] if command in PRIMARY else [cid for name in names for cid in PRIMARY[name]]
    return [(chart_id, built[chart_id]) for chart_id in dict.fromkeys(targets) if chart_id in built]


def load_snapshot(path):
    """Bounded JSON read that rejects non-finite numbers and duplicate keys."""
    def reject_constant(_):
        raise ValueError("Nonfinite JSON constant")

    def finite_float(text):
        value = float(text)
        if not math.isfinite(value):
            raise ValueError("Nonfinite JSON number")
        return value

    def unique_pairs(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError("Duplicate JSON key")
            obj[key] = value
        return obj

    with open(path, "rb") as handle:
        raw = handle.read(MAX_FILE_BYTES + 1)
    if len(raw) > MAX_FILE_BYTES:
        raise ValueError("Input exceeds size limit")
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_pairs,
                          parse_float=finite_float, parse_constant=reject_constant)
    except RecursionError:
        raise ValueError("JSON nesting too deep") from None


def listing():
    return {command: {"default": list(PRIMARY[command]), "available": list(AVAILABLE[command])}
            for command in PRIMARY}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", help="Validated research.json snapshot")
    parser.add_argument("--command", default="all", choices=COMMANDS)
    parser.add_argument("--chart", action="append",
                        help="Repeatable chart ID; omit for the command's primary charts")
    parser.add_argument("--sessions", type=int, default=None,
                        help="Recent observed sessions for price charts (default 70; risk 126)")
    parser.add_argument("--out", help="Write chart blocks to this file instead of stdout")
    parser.add_argument("--list", action="store_true", help="List chart IDs per command and exit")
    args = parser.parse_args(argv)
    if args.list:
        print(json.dumps({"commands": listing()}, indent=2))
        return 0
    if not args.input:
        print("ERROR: --input is required", file=sys.stderr)
        return 2
    try:
        from audit import reject_overwrite
        if args.out:
            reject_overwrite(args.out, args.input)
        d = load_snapshot(args.input)
        from research import validate
        gate = validate(d)
        if gate["errors"]:
            raise ValueError("validation blocked: " + "; ".join(gate["errors"][:3]))
        sessions = args.sessions if args.sessions is not None else (126 if args.command == "risk" else 70)
        charts = charts_for(d, args.command, sessions=sessions, selected=args.chart)
    except (OSError, ValueError, KeyError, TypeError, ImportError, OverflowError) as exc:
        print("ERROR: chat charts blocked (" + type(exc).__name__ + "): " + str(exc), file=sys.stderr)
        return 2
    text = "\n\n".join(chart_fence(spec) for _, spec in charts)
    if not charts:
        print("No chart available from this validated snapshot for the requested command.", file=sys.stderr)
    if args.out:
        target = Path(args.out)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text((text + "\n") if text else "", encoding="utf-8")
    elif text:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

