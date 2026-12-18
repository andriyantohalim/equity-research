"""Synthetic ledger contract tests."""
import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from corporate_events import calculate


def fixture():
    at = "2026-01-01T12:00:00Z"
    return {"as_of":"2026-02-01T00:00:00Z","issuer":"Synthetic Issuer","currency":"USD","coverage":"complete","sources":[{"id":"s","url":"https://example.invalid/filing","available_at":at}],"events":[{"id":"e","case_id":"c","kind":"acquisition","title":"Synthetic transaction","status":"announced","materiality":"high","available_at":at,"announced_at":at,"source_ids":["s"],"observations":{},"already_reflected":False}]}


class CorporateEventTests(unittest.TestCase):
    def test_latest_cancelled(self):
        d = fixture(); e = copy.deepcopy(d["events"][0]); e.update(id="e2", status="cancelled", available_at="2026-01-10T00:00:00Z"); d["events"].append(e)
        self.assertEqual(calculate(d)["latest_events"][0]["status"], "cancelled")
    def test_reject_duplicate_future_and_missing_source(self):
        for change in ({"available_at":"2027-01-01T00:00:00Z"},{"source_ids":["unknown"]}):
            d = fixture(); d["events"][0].update(change)
            with self.assertRaises(ValueError): calculate(d)
        d = fixture(); d["events"].append(copy.deepcopy(d["events"][0]))
        with self.assertRaises(ValueError): calculate(d)
    def test_empty_and_blocked(self):
        d = fixture(); d["events"] = []; self.assertEqual(calculate(d)["latest_events"], [])
        d = fixture(); d["coverage"] = "blocked"
        with self.assertRaises(ValueError): calculate(d)
