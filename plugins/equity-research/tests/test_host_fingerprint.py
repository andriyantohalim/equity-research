import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
from host_fingerprint import fingerprint, template

class FingerprintTests(unittest.TestCase):
    def test_unknown_stays_unknown(self):
        data = fingerprint(template("chatgpt"))
        self.assertEqual(data["capabilities"]["python_execution"]["status"], "unknown")
        self.assertEqual(data["host_acceptance"], "not_established")
        self.assertEqual(data, fingerprint(template("chatgpt")))

    def test_observation_requires_digest(self):
        record = template("codex")
        record["capabilities"]["skill_loading"] = {"status": "available"}
        with self.assertRaises(ValueError):
            fingerprint(record)
        record["capabilities"]["skill_loading"]["evidence_sha256"] = "a"*64
        self.assertNotEqual(fingerprint(record)["fingerprint_sha256"], fingerprint(template("codex"))["fingerprint_sha256"])

    def test_redacts_unrecognized_fields(self):
        record = template("copilot")
        record["private_path"] = "/home/private"
        self.assertNotIn("private_path", fingerprint(record))
        del record["capabilities"]["remote_mcp"]
        with self.assertRaises(ValueError):
            fingerprint(record)
