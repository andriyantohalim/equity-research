import sys,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from debug_checks import timed,binding
from debug_config import configure
class CheckTests(unittest.TestCase):
    def test_measured_and_sanitized_failure(self):
        def bad():raise ValueError("private source /path")
        row,value=timed("quality",bad)
        self.assertEqual(row["status"],"fail")
        self.assertGreaterEqual(row["duration_ms"],0)
        self.assertIsNone(value)
        self.assertNotIn("private",str(row))
    def test_missing_and_verified_session(self):
        c=configure("debug","copilot","session",["fundamentals"])
        self.assertEqual(binding(c)[0]["status"],"not_run")
        with patch("debug_checks.verify_session",return_value={"status":"hashes_match"}) as v:
            self.assertEqual(binding(c,"source","folder")[0]["status"],"pass")
            v.assert_called_once_with("source","folder",["fundamentals"])
        with patch("debug_checks.verify_session",side_effect=OSError("private")):
            self.assertEqual(binding(c,"source","folder")[0]["status"],"blocked")
