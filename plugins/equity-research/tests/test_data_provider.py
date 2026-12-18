"""Synthetic inventory tests; no live MCP calls."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from data_provider import plan
from acquisition_fallback import acquire, ProviderUnavailable


def provider(ident, kind="structured", **changes):
    return dict({"id": ident, "kind": kind, "datasets": ["prices", "financials"],
                 "authorized": True, "read_only": True, "instrument_only": True,
                 "contract_verified": True}, **changes)


class DataProviderTests(unittest.TestCase):
    def test_dataset_priority(self):
        inventory = [provider("public", "secondary"), provider("broker"), provider("filing", "primary")]
        self.assertEqual(plan("prices", inventory)["candidate_ids"], ["broker", "filing", "public"])
        self.assertEqual(plan("financials", inventory)["candidate_ids"], ["filing", "broker", "public"])

    def test_no_connector_and_no_sources(self):
        self.assertEqual(plan("prices", [provider("public", "secondary")])["candidate_ids"], ["public"])
        self.assertEqual(plan("prices", [])["candidate_ids"], [])
        self.assertFalse(plan("prices", [])["executed"])

    def test_permissions_and_scope(self):
        inventory = [provider("safe")]
        for flag in ("authorized", "read_only", "instrument_only", "contract_verified"):
            inventory.append(provider(flag, **{flag: False}))
        inventory.append(provider("other", datasets=["news"]))
        self.assertEqual(plan("prices", inventory)["candidate_ids"], ["safe"])

    def test_explicit_source_constraints(self):
        inventory = [provider("broker"), provider("public", "secondary")]
        self.assertEqual(plan("prices", inventory, allowed_ids=["public"])["candidate_ids"], ["public"])
        self.assertEqual(plan("prices", inventory, allowed_ids=[])["candidate_ids"], [])

    def test_malformed_or_unknown_fails(self):
        for inventory in ([provider("a", authorized="true")], [provider("a"), provider("a")],
                          [provider("a", kind="unknown")], [provider("a", token="synthetic")],
                          [provider("a", datasets=["portfolio"])], [{}]):
            with self.subTest(inventory=inventory), self.assertRaises(ValueError):
                plan("prices", inventory)
        with self.assertRaises(ValueError):
            plan("portfolio", [])

    def test_fallback_records_actual_attempts(self):
        def denied():
            raise ProviderUnavailable("subscription_required", "Synthetic entitlement failure")
        fetchers = {"broker": denied, "public": lambda: {"synthetic": True}}
        ids = plan("prices", [provider("public", "secondary"), provider("broker")])["candidate_ids"]
        value, state = acquire([(ident, fetchers[ident]) for ident in ids])
        self.assertEqual(value, {"synthetic": True})
        self.assertEqual(state["attempts"], [{"provider": "broker", "outcome": "subscription_required"},
                                             {"provider": "public", "outcome": "success"}])

    def test_integrity_failure_does_not_fallback(self):
        def invalid():
            raise ValueError("Wrong security")
        with self.assertRaises(ValueError):
            acquire([("broker", invalid), ("public", lambda: {"synthetic": True})])

    def test_stable_ties(self):
        self.assertEqual(plan("prices", [provider("z"), provider("a")])["candidate_ids"], ["z", "a"])

    def test_local_execution_obeys_inventory_and_validation(self):
        from data_provider import execute_local
        from unittest.mock import Mock
        approved=Mock(return_value={"synthetic": True})
        denied=Mock(return_value={"synthetic": False})
        validator=Mock()
        value,state=execute_local("prices",[provider("denied",authorized=False),provider("approved")],
                                  {"denied":denied,"approved":approved},validator)
        self.assertEqual(value,{"synthetic":True})
        self.assertEqual(state["attempts"],[{"provider":"approved","outcome":"success"}])
        denied.assert_not_called()
        validator.assert_called_once_with(value)
        with self.assertRaises(ValueError):
            execute_local("prices",[provider("approved")],{"approved":approved},Mock(side_effect=ValueError("wrong issuer")))
