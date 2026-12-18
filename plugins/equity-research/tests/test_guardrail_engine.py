import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from guardrail_engine import run_checks, digest

class EngineTests(unittest.TestCase):
    def test_blocked_exception_and_failure(self):
        def fail(*args):
            raise RuntimeError("secret")
        result = run_checks({}, {}, [("good", lambda *a: []), ("bad", fail), ("missing", lambda *a: ["missing"])])
        self.assertEqual(result["status"], "blocked")
        self.assertNotIn("secret", str(result))
        self.assertEqual([x["status"] for x in result["checks"]], ["pass","blocked","blocked"])
    def test_no_checks_or_duplicate(self):
        self.assertEqual(run_checks({}, {}, [])["status"], "blocked")
        self.assertEqual(run_checks({}, {}, [("a",lambda *a: []),("a",lambda *a: [])])["status"], "blocked")
    def test_stable_hash(self):
        self.assertEqual(digest({"a":1,"b":2}), digest({"b":2,"a":1}))
