import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
from activation_challenge import challenge

class ActivationTests(unittest.TestCase):
    def test_marker_not_qualification(self):
        self.assertEqual(challenge("a"*32, qualify=lambda: {"core_qualified": True})["status"], "blocked")
        with self.assertRaises(ValueError):
            challenge("EQUITY_RESEARCH_PLUGIN_READY")
    def test_nonce_bound_result(self):
        def probe():
            return {"core_qualified": True, "execution": {"fundamentals": "pass"}, "fundamentals_sha256": "b"*64}
        first = challenge("a"*32, qualify=probe)
        second = challenge("c"*32, qualify=probe)
        self.assertEqual(first["status"], "qualified")
        self.assertNotEqual(first["receipt_sha256"], second["receipt_sha256"])
        self.assertEqual(first["host_acceptance"], "not_established")
