"""Skipped-test detection must read the unittest summary, not any log substring."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from local_regression import skipped_summary

PASSING = "....................\n\n----------------------------------------------------------------------\nRan 20 tests in 1.2s\n\nOK\n"
SKIPPED_OK = PASSING.replace("OK\n", "OK (skipped=1)\n")


class SkipSummaryTests(unittest.TestCase):
    def test_reports_unittest_skip_summaries(self):
        self.assertTrue(skipped_summary(SKIPPED_OK))
        self.assertTrue(skipped_summary("FAILED (failures=1, skipped=2)\n"))
        self.assertTrue(skipped_summary("OK (skipped=12)"))

    def test_ignores_clean_runs_and_unrelated_text(self):
        self.assertFalse(skipped_summary(""))
        self.assertFalse(skipped_summary(PASSING))
        self.assertFalse(skipped_summary("test_x (m.C.test_x) ... skipped 'reporting runtime'\n\nOK\n"))
        self.assertFalse(skipped_summary("warning: skipped=3 rows were unavailable\nOK\n"))
        self.assertFalse(skipped_summary("skipped=2\n"))
        self.assertFalse(skipped_summary("Exact dependency constraints verified\n"))


if __name__ == "__main__":
    unittest.main()
