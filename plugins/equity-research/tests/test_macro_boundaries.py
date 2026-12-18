"""Point-in-time and calendar CLI regression tests using synthetic inputs."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import economic_calendar as ec
import macro_correlation as mc
import macro_data as md
from test_macro_research import event, obs, pairs, CUTOFF, SOURCE


class MacroBoundaryTests(unittest.TestCase):
    def test_snapshot_inclusive_and_equivalent_offsets(self):
        rows = [obs("UNRATE", "2025-01-01", 4.1, "2025-02-07T13:30:00Z"),
                obs("UNRATE", "2025-01-01", 4.2, "2025-03-07T08:30:00-05:00")]
        d = {"as_of": CUTOFF, "observations": list(reversed(rows))}
        self.assertEqual(md.snapshot(d, "2025-02-07T13:29:59Z"), [])
        self.assertEqual(md.snapshot(d, "2025-02-07T21:30:00+08:00")[0]["value"], 4.1)
        self.assertEqual(md.snapshot(d, "2025-03-07T13:30:00Z")[0]["value"], 4.2)
        duplicate = dict(rows[1], available_at="2025-03-07T13:30:00Z")
        with self.assertRaises(ValueError):
            md.validate(dict(d, observations=rows + [duplicate]))
        with self.assertRaises(ValueError):
            md.snapshot(d, "2025-07-01T00:00:00Z")

    def test_macro_source_credentials_and_nonfinite(self):
        for url in ("http://example.com/x", "https://example.com/x?token=synthetic",
                    "https://example.com/x#fragment", "https://user@example.com/x"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                md.source(url)
        for value in (True, False, "4.2", float("inf"), float("-inf"), float("nan")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                md.numeric(value)

    def test_correlation_sample_boundary_and_inverse(self):
        self.assertEqual(mc.calculate(pairs(29))["overall"]["status"], "insufficient_sample")
        p = pairs(30)
        for row in p["pairs"]:
            row["return"] = -0.02 * row["x"]
        original = mc.calculate(p)
        self.assertAlmostEqual(original["overall"]["pearson"], -1)
        self.assertAlmostEqual(original["overall"]["spearman"], -1)
        self.assertAlmostEqual(original["overall"]["slope"], -0.02)
        self.assertEqual(original["rolling_observations"]["60"], [])
        p["pairs"].reverse()
        self.assertEqual(mc.calculate(p), original)
        self.assertEqual(mc.calculate(pairs(60))["rolling_observations"]["60"][0]["n"], 60)

    def test_surprise_window_boundaries(self):
        p = pairs(30)
        p["transform"] = "surprise"
        p["pairs"][0]["available_at"] = p["pairs"][0]["start"]
        self.assertEqual(mc.calculate(p)["overall"]["n"], 30)
        p["pairs"][0]["available_at"] = "2023-12-31T23:59:59Z"
        with self.assertRaises(ValueError):
            mc.calculate(p)

    def test_calendar_inclusive_window_and_no_future_actual(self):
        cutoff = "2025-06-30T00:00:00Z"
        at_start = event("start", "confirmed", when=cutoff)
        at_end = event("end", "confirmed", when="2025-07-07T00:00:00Z")
        after = event("after", "confirmed", when="2025-07-07T00:00:01Z")
        overdue = event("overdue", "confirmed", when="2025-06-29T23:59:59Z")
        postponed = event("postponed", "postponed", when=None)
        result = ec.calendar({"as_of": cutoff, "events": [after, overdue, at_end, postponed, at_start]},
                             "economic", days=7)
        self.assertEqual([r["id"] for r in result["upcoming"]], ["start", "end"])
        self.assertEqual({r["id"] for r in result["unresolved_schedule"]}, {"overdue", "postponed"})
        self.assertEqual(result["completed"], [])
        bad = dict(at_start, actual=0, unit="percent", actual_source=SOURCE)
        with self.assertRaises(ValueError):
            ec.validate({"as_of": cutoff, "events": [bad]})

    def test_zero_surprise_is_not_missing_and_duplicate_event_rejected(self):
        e = event()
        e.update(actual=0, consensus=0)
        data = {"as_of": CUTOFF, "events": [e]}
        self.assertEqual(ec.calendar(data, "economic")["completed"][0]["surprise"], 0)
        with self.assertRaises(ValueError):
            ec.validate(dict(data, events=[e, copy.deepcopy(e)]))

    def test_both_calendar_clis_and_rejected_input(self):
        econ = event("cpi")
        equity = event("earnings", "confirmed", "earnings_release", "2025-07-10T16:00:00-04:00")
        equity.update(scope="equity", subject="SYNTH")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "events.json"
            source.write_text(json.dumps({"as_of": CUTOFF, "events": [econ, equity]}), encoding="utf-8")
            for script, scope, key, expected in (
                    ("economic_calendar.py", "economic", "completed", "cpi"),
                    ("equity_calendar.py", "equity", "upcoming", "earnings")):
                with self.subTest(script=script):
                    out = root / (scope + ".json")
                    cmd = [sys.executable, str(ROOT / "scripts" / script), "--input", str(source),
                           "--out", str(out), "--days", "30", "--timezone", "Asia/Singapore"]
                    subprocess.run(cmd, capture_output=True, text=True, check=True)
                    result = json.loads(out.read_text(encoding="utf-8"))
                    self.assertEqual(result["scope"], scope)
                    self.assertEqual([row["id"] for row in result[key]], [expected])
            source.write_text(json.dumps({"as_of": CUTOFF, "events": [econ, econ]}), encoding="utf-8")
            rejected = root / "rejected.json"
            bad = subprocess.run([sys.executable, str(ROOT / "scripts/economic_calendar.py"),
                                  "--input", str(source), "--out", str(rejected)],
                                 capture_output=True, text=True)
            self.assertNotEqual(bad.returncode, 0)
            self.assertFalse(rejected.exists())


if __name__ == "__main__":
    unittest.main()
