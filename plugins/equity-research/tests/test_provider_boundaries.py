"""Offline provider boundary and failure-path regressions (synthetic only)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from acquisition_fallback import acquire, ProviderUnavailable
from data_provider import plan, PREFERENCES


def descriptor(ident, kind="structured", **changes):
    return dict({"id": ident, "kind": kind, "datasets": list(PREFERENCES),
                 "authorized": True, "read_only": True, "instrument_only": True,
                 "contract_verified": True}, **changes)


class ProviderBoundaryTests(unittest.TestCase):
    def test_all_datasets_rank_all_provider_kinds(self):
        for dataset, ranking in PREFERENCES.items():
            with self.subTest(dataset=dataset):
                inventory = [descriptor(kind, kind) for kind in reversed(ranking)]
                result = plan(dataset, inventory)
                self.assertEqual(result["candidate_ids"], list(ranking))
                self.assertEqual(result["scope"], "plan_only")
                self.assertIs(result["executed"], False)

    def test_allowlist_cannot_override_permissions(self):
        for flag in ("authorized", "read_only", "instrument_only", "contract_verified"):
            with self.subTest(flag=flag):
                self.assertEqual(plan("prices", [descriptor("x", **{flag: False})],
                                      allowed_ids=["x"])["candidate_ids"], [])
        self.assertEqual(plan("prices", [descriptor("x")],
                              allowed_ids=["nonexistent"])["candidate_ids"], [])

    def test_malformed_inventory_even_when_disallowed(self):
        for row in (descriptor("x", authorized=1), descriptor("x", datasets="prices"),
                    descriptor("x", datasets=[None]), descriptor(" " ),
                    descriptor("x" * 201), descriptor("x", kind=None)):
            with self.subTest(row=row), self.assertRaises(ValueError):
                plan("prices", [row], allowed_ids=[])
        for allow in ("x", [None], [" "], {}):
            with self.subTest(allow=allow), self.assertRaises(ValueError):
                plan("prices", [descriptor("x")], allowed_ids=allow)

    def test_no_attempts_and_exhausted_rate_limits(self):
        data, state = acquire([])
        self.assertIsNone(data)
        self.assertEqual(state["status"], "missing")
        self.assertEqual(state["attempts"], [])
        first = Mock(side_effect=ProviderUnavailable("rate_limited", "Synthetic"))
        second = Mock(side_effect=ProviderUnavailable("rate_limited", "Synthetic"))
        data, state = acquire([("first", first), ("second", second)])
        self.assertIsNone(data)
        self.assertEqual(state["status"], "provider_error")
        self.assertEqual(state["attempts"], [
            {"provider": "first", "outcome": "rate_limited"},
            {"provider": "second", "outcome": "rate_limited"}])
        first.assert_called_once_with()
        second.assert_called_once_with()

    def test_mixed_exhaustion_and_null_response(self):
        data, state = acquire([
            ("empty", lambda: None),
            ("stale", Mock(side_effect=ProviderUnavailable("stale", "Synthetic")))])
        self.assertIsNone(data)
        self.assertEqual(state["status"], "missing")
        self.assertEqual(state["attempts"], [{"provider": "empty", "outcome": "missing"},
                                            {"provider": "stale", "outcome": "stale"}])

    def test_stop_after_success_or_integrity_failure(self):
        untouched = Mock(return_value={"synthetic": True})
        data, state = acquire([("first", lambda: {"synthetic": True}),
                               ("unused", untouched)])
        self.assertEqual(data, {"synthetic": True})
        self.assertEqual(len(state["attempts"]), 1)
        untouched.assert_not_called()
        for exc in (ValueError("Wrong issuer"), RuntimeError("Unexpected failure")):
            with self.subTest(exc=exc), self.assertRaises(type(exc)):
                acquire([("first", Mock(side_effect=exc)), ("unused", untouched)])
            untouched.assert_not_called()

    def test_provider_cli_boundary(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "inventory.json"
            path.write_text(json.dumps([descriptor("broker"), descriptor("public", "secondary")]),
                            encoding="utf-8")
            command = [sys.executable, str(ROOT / "scripts/data_provider.py"),
                       "--dataset", "prices", "--inventory", str(path)]
            ok = subprocess.run(command + ["--allow", "public"], capture_output=True,
                                text=True, check=True)
            self.assertEqual(json.loads(ok.stdout)["candidate_ids"], ["public"])
            path.write_text('{"invalid": true}', encoding="utf-8")
            bad = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(bad.returncode, 2)
            self.assertEqual(bad.stdout, "")


if __name__ == "__main__":
    unittest.main()
