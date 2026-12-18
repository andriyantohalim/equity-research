import contextlib
import copy
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import chat_charts
from research import fundamentals, read, technical, valuation


def synthetic():
    d = read(ROOT / "examples/synthetic.json")
    assert d["synthetic"] is True
    return d


def synthetic_full():
    d = read(ROOT / "examples/synthetic_full.json")
    assert d["synthetic"] is True
    return d


def report_fixture():
    d = json.loads((ROOT / "examples/report-v3-synthetic.json").read_text(encoding="utf-8"))
    assert d["synthetic"] is True
    return d


def competitive_fixture():
    d = json.loads((ROOT / "examples/competitive-synthetic.json").read_text(encoding="utf-8"))
    assert d["synthetic"] is True
    return d


def dividend_fixture():
    d = {"as_of": "2025-12-31", "synthetic": True, "security": {"ticker": "SYN", "currency": "USD"},
         "sources": [{"id": "s"}], "price_basis": "raw",
         "prices": [{"date": "2025-12-31", "close": 20, "source_id": "s"}]}
    meta = {"source_ids": ["s"], "available_on": "2025-12-31"}
    events = [{**meta, "ex_date": f"{year}-06-01", "kind": "regular", "dps": value}
              for year, value in ((2022, 1), (2023, 1.1), (2024, 1.2), (2025, 1.5))]
    events.append({**meta, "ex_date": "2025-06-01", "kind": "special", "dps": .5})
    d["dividend_analysis"] = {
        **meta, "currency": "USD", "share_basis": "split_adjusted_to_as_of",
        "sector_basis": "operating_company", "coverage_status": "complete",
        "coverage_start": "2022-01-01", "coverage_end": "2025-12-31",
        "basis_note": "Synthetic fixture", "events": events,
        "forward": {**meta, "annual_regular_dps": 1.6, "method": "announced_annual",
                    "basis_note": "Synthetic"},
        "current_shares": {**meta, "date": "2025-12-31", "shares": 100},
        "capital": [{**meta, "period_type": "ttm", "period_start": "2025-01-01",
                     "period_end": "2025-12-31", "basis_note": "Synthetic",
                     "common_dividends_paid": 150, "common_net_income": 200, "cfo": 300,
                     "capex": 100, "repurchases": 80, "issuance": 20}],
        "stress": [{**meta, "name": "bear", "fcf": -20, "common_dividends": 150,
                    "basis_note": "Synthetic assumption"}],
        "ddm": {**meta, "method": "gordon", "next_dps": 1.6, "cost_of_equity": .10,
                "terminal_growth": .02, "basis_note": "Synthetic assumption"},
    }
    return d


def parsed_blocks(text):
    marker = "```chart\n"
    return [json.loads(part.rsplit("\n```", 1)[0]) for part in text.split(marker)[1:]]


class ChatChartTests(unittest.TestCase):
    def test_technical_charts_match_calculations(self):
        d = synthetic()
        charts = dict(chat_charts.technical_charts(d))
        for spec in charts.values():
            chat_charts.validate_spec(spec)
        self.assertEqual(set(charts), {"price-trend", "rsi", "macd", "volume", "drawdown", "volatility"})
        price = charts["price-trend"]
        self.assertEqual(price["chart_spec"]["chartType"], "Line Chart")
        self.assertTrue(price["chart_spec"]["title"].startswith("SYNTHETIC | "))
        self.assertIn("USD/share", price["chart_spec"]["subtitle"])
        indicators = technical(d)
        window = indicators[-70:]
        close = {v["date"]: v["price"] for v in price["data"]["values"] if v["series"] == "Close"}
        self.assertEqual(close, {r["date"]: round(r["close"], 4) for r in window})
        # Fixture has fewer than 200 sessions, so SMA200 is unavailable, not zero.
        self.assertNotIn("SMA200", {v["series"] for v in price["data"]["values"]})
        rsi = charts["rsi"]["data"]["values"]
        self.assertEqual(rsi[-1]["rsi14"], round(indicators[-1]["rsi14"], 2))
        macd = charts["macd"]["data"]["values"]
        self.assertEqual(macd[-1]["macd"], round(indicators[-1]["macd"], 4))
        drawdown = charts["drawdown"]["data"]["values"]
        self.assertEqual(drawdown[-1]["drawdown_pct"], round(indicators[-1]["drawdown"] * 100, 2))

    def test_row_cap_and_missing_warmup(self):
        d = synthetic()
        for spec in dict(chat_charts.technical_charts(d, sessions=10000)).values():
            self.assertLessEqual(len(spec["data"]["values"]), chat_charts.MAX_ROWS)
            chat_charts.validate_spec(spec)
        short = copy.deepcopy(d)
        short["prices"] = short["prices"][-10:]
        charts = dict(chat_charts.technical_charts(short))
        self.assertEqual(set(charts), {"price-trend", "volume", "drawdown"})
        series = {v["series"] for v in charts["price-trend"]["data"]["values"]}
        self.assertEqual(series, {"Close"})
        for spec in charts.values():
            for row in spec["data"]["values"]:
                self.assertNotIn(None, row.values())

    def test_fundamentals_charts_match_calculations(self):
        d = synthetic()
        charts = dict(chat_charts.fundamentals_charts(d))
        self.assertEqual(set(charts), {"annual-earnings-cash", "margins-trend"})
        annual = [r for r in d["financials"] if r["period_type"] == "annual"]
        revenue = [v for v in charts["annual-earnings-cash"]["data"]["values"] if v["metric"] == "Revenue"]
        self.assertEqual([v["period_end"] for v in revenue], [r["period_end"] for r in annual][-5:])
        self.assertAlmostEqual(revenue[-1]["value"] / revenue[0]["value"],
                               annual[-1]["revenue"] / annual[0]["revenue"], places=3)
        self.assertIn("USD k", charts["annual-earnings-cash"]["chart_spec"]["subtitle"])
        margins = [v for v in charts["margins-trend"]["data"]["values"] if v["metric"] == "Gross margin"]
        expected = fundamentals(d)
        self.assertEqual({v["period_end"]: v["margin_pct"] for v in margins},
                         {r["period_end"]: round(c["gross_margin"] * 100, 2)
                          for r, c in zip(annual, expected) if c["gross_margin"] is not None})
        for spec in charts.values():
            chat_charts.validate_spec(spec)
        partial = copy.deepcopy(d)
        for row in partial["financials"]:
            if row["period_type"] == "annual":
                row.pop("net_income", None)
                row.pop("cfo", None)
        metrics = {v["metric"] for v in dict(chat_charts.fundamentals_charts(partial))["annual-earnings-cash"]["data"]["values"]}
        self.assertEqual(metrics, {"Revenue"})
        self.assertNotIn(0.0, {v["value"] for v in dict(chat_charts.fundamentals_charts(partial))["annual-earnings-cash"]["data"]["values"]})

    def test_fundamentals_requires_two_periods(self):
        d = synthetic()
        d["financials"] = [r for r in d["financials"] if r["period_type"] == "annual"][-1:]
        self.assertEqual(chat_charts.fundamentals_charts(d), [])

    def test_valuation_charts(self):
        d = synthetic_full()
        charts = dict(chat_charts.valuation_charts(d))
        self.assertEqual(set(charts), {"dcf-scenarios"})
        scenarios = valuation(d)
        rows = charts["dcf-scenarios"]["data"]["values"]
        self.assertEqual([(r["scenario"], r["per_share"]) for r in rows],
                         [(s["name"], round(s["per_share"], 2)) for s in scenarios])
        self.assertIn("researcher-estimated", charts["dcf-scenarios"]["chart_spec"]["subtitle"])
        forecast = dict(chat_charts.valuation_charts(synthetic()))["dcf-forecast"]
        base = valuation(synthetic())[0]
        self.assertEqual(len(forecast["data"]["values"]), len(base["forecast"]))
        self.assertEqual(forecast["data"]["values"][0]["forecast_year"], "Year 1")
        first = forecast["data"]["values"][0]["fcff"]
        second = forecast["data"]["values"][1]["fcff"]
        self.assertAlmostEqual(second / first, base["forecast"][1]["fcff"] / base["forecast"][0]["fcff"], places=3)
        for spec in charts.values():
            chat_charts.validate_spec(spec)

    def test_validator_rejects_invalid_specs(self):
        good = dict(chat_charts.technical_charts(synthetic()))["rsi"]
        mutate = [
            lambda s: s["chart_spec"].__setitem__("chartType", "Radar Chart"),
            lambda s: s["chart_spec"].__setitem__("title", " "),
            lambda s: s["data"]["values"][0].__setitem__("rsi14", None),
            lambda s: s["data"]["values"][0].__setitem__("rsi14", float("nan")),
            lambda s: s.__setitem__("data", {"url": "https://example.invalid/data.json"}),
            lambda s: s["semantic_types"].__setitem__("rsi14", "Unknown"),
            lambda s: s["chart_spec"].__setitem__("encodings", {"x": "date", "y": "missing"}),
            lambda s: s["chart_spec"].__setitem__("encodings", {"x": "date"}),
            lambda s: s["data"].__setitem__("values", s["data"]["values"] * 30),
        ]
        for edit in mutate:
            spec = copy.deepcopy(good)
            edit(spec)
            with self.assertRaises(ValueError):
                chat_charts.validate_spec(spec)
        grouped = copy.deepcopy(good)
        grouped["chart_spec"]["chartType"] = "Grouped Bar Chart"
        with self.assertRaises(ValueError):
            chat_charts.validate_spec(grouped)

    def test_number_helpers(self):
        self.assertIsNone(chat_charts.number(True))
        self.assertIsNone(chat_charts.number(float("inf")))
        self.assertIsNone(chat_charts.number("1"))
        self.assertEqual(chat_charts.number(0), 0)
        self.assertEqual(chat_charts.scaled([1500, 200]), (1e3, "k"))
        self.assertEqual(chat_charts.scaled([3, 4]), (1, ""))
        self.assertEqual(chat_charts.sources(["b", "a", "a"]), "sources: a, b")
        self.assertEqual(chat_charts.sources([]), "no source IDs")

    def test_dividend_earnings_segment_and_peer_charts(self):
        stacked = dict(chat_charts.dividend_charts(dividend_fixture()))["dividend-history"]
        self.assertEqual(stacked["chart_spec"]["chartType"], "Stacked Bar Chart")
        special = {v["year"]: v["dps"] for v in stacked["data"]["values"] if v["kind"] == "Special"}
        self.assertEqual(special[2025], 0.5)
        self.assertEqual(special[2024], 0.0)
        regular_only = dividend_fixture()
        regular_only["dividend_analysis"]["events"] = [e for e in regular_only["dividend_analysis"]["events"]
                                                       if e["kind"] == "regular"]
        simple = dict(chat_charts.dividend_charts(regular_only))["dividend-history"]
        self.assertEqual(simple["chart_spec"]["chartType"], "Bar Chart")
        self.assertEqual(len(simple["data"]["values"]), 4)
        d = report_fixture()
        earnings = dict(chat_charts.earnings_charts(d))["earnings-actual-vs-consensus"]
        self.assertEqual(earnings["chart_spec"]["chartType"], "Grouped Bar Chart")
        actual = [v["value"] for v in earnings["data"]["values"] if v["kind"] == "Reported actual"]
        consensus = [v["value"] for v in earnings["data"]["values"] if v["kind"] == "Pre-release consensus"]
        self.assertEqual(actual, [2.0, 2.1])
        self.assertEqual(consensus, [1.9, 2.0])
        segments = dict(chat_charts.segment_charts(d))["segment-revenue"]
        self.assertEqual({v["segment"]: v["revenue"] for v in segments["data"]["values"]},
                         {"Synthetic segment A": 100.0, "Synthetic segment B": 50.0})
        peers = dict(chat_charts.competitive_charts(competitive_fixture()))["competitive-peer-bars"]
        self.assertEqual({v["ticker"]: v["value"] for v in peers["data"]["values"]},
                         {"DEMO": 20.0, "P1": 10.0, "P2": 15.0, "P3": 25.0})
        self.assertIn("not a ranking or rating", peers["chart_spec"]["subtitle"])
        macro = dict(chat_charts.macro_charts(d))["macro-series"]
        self.assertEqual([v["value"] for v in macro["data"]["values"]], [100.0, 101.0])
        for spec in (stacked, simple, earnings, segments, peers, macro):
            chat_charts.validate_spec(spec)

    def test_empty_inputs_produce_no_charts(self):
        d = {"security": {"ticker": "SYN", "currency": "USD"}, "as_of": "2025-12-31",
             "financials": [], "prices": [], "valuation": []}
        self.assertEqual(chat_charts.charts_for(d, "all"), [])
        for name in ("dividend", "earnings", "segments", "competitive", "macro"):
            self.assertEqual(chat_charts.charts_for(d, name), [])

    def test_chart_selection_and_errors(self):
        d = synthetic()
        ids = [cid for cid, _ in chat_charts.charts_for(d, "all")]
        self.assertIn("price-trend", ids)
        defaults = {cid for name in chat_charts.PRIMARY for cid in chat_charts.PRIMARY[name]}
        self.assertTrue(set(ids) <= defaults)
        chosen = chat_charts.charts_for(d, "technical", selected=["volume"])
        self.assertEqual([cid for cid, _ in chosen], ["volume"])
        with self.assertRaises(ValueError):
            chat_charts.charts_for(d, "unknown")
        with self.assertRaises(ValueError):
            chat_charts.charts_for(d, "technical", selected=["missing-chart"])
        with self.assertRaises(ValueError):
            chat_charts.technical_charts(d, sessions=0)

    def test_cli_blocks_output_and_errors(self):
        source = str(ROOT / "examples/synthetic.json")
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = chat_charts.main(["--input", source, "--command", "technical", "--chart", "price-trend"])
        self.assertEqual(code, 0)
        blocks = parsed_blocks(buffer.getvalue())
        self.assertEqual(len(blocks), 1)
        chat_charts.validate_spec(blocks[0])
        self.assertEqual(blocks[0]["chart_spec"]["chartType"], "Line Chart")
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "chat.md"
            with contextlib.redirect_stderr(io.StringIO()):
                code = chat_charts.main(["--input", source, "--command", "fundamentals", "--out", str(target)])
            self.assertEqual(code, 0)
            charts = parsed_blocks(target.read_text(encoding="utf-8"))
            self.assertEqual([c["chart_spec"]["chartType"] for c in charts],
                             ["Grouped Bar Chart", "Line Chart"])
        with contextlib.redirect_stdout(io.StringIO()) as listing:
            self.assertEqual(chat_charts.main(["--list"]), 0)
        commands = json.loads(listing.getvalue())["commands"]
        self.assertEqual(commands["technical"]["default"], ["price-trend", "rsi", "macd"])
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(chat_charts.main(["--command", "technical"]), 2)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(chat_charts.main(["--input", source, "--command", "technical",
                                               "--chart", "dcf-forecast"]), 2)
        discarded = io.StringIO()
        with contextlib.redirect_stdout(discarded), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(chat_charts.main(["--input", source, "--command", "dividend"]), 0)
        self.assertEqual(discarded.getvalue(), "")

    def test_snapshot_validation_blocks_invalid_input(self):
        d = synthetic()
        d["prices"][-1]["close"] = -5
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text(json.dumps(d), encoding="utf-8")
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(chat_charts.main(["--input", str(path), "--command", "technical"]), 2)
            nan_path = Path(tmp) / "nan.json"
            nan_path.write_text('{"value": NaN}', encoding="utf-8")
            with self.assertRaises(ValueError):
                chat_charts.load_snapshot(nan_path)
            nan_float = Path(tmp) / "double.json"
            nan_float.write_text('{"value": 1e400}', encoding="utf-8")
            with self.assertRaises(ValueError):
                chat_charts.load_snapshot(nan_float)
