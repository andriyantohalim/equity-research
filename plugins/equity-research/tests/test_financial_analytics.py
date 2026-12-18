import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from financial_analytics import ratio, delta, model, consecutive

class AnalyticsTests(unittest.TestCase):
    def test_missing_and_denominator(self):
        for d in (0,-1,None,float("nan"),True):
            self.assertIsNone(ratio(1,d))
        self.assertIsNone(delta(None,1))
        self.assertEqual(ratio(-2,4),-.5)
    def test_model(self):
        self.assertEqual(model("x",{"a":2},{"a":3},lambda x:"ok")["value"],6)
        self.assertEqual(model("x",{"a":None},{"a":3},lambda x:"ok")["missing"],["a"])
    def test_years(self):
        self.assertTrue(consecutive({"period_end":"2025-12-31"},{"period_end":"2024-12-31"}))
        self.assertFalse(consecutive({"period_end":"2025-12-31"},{"period_end":"2023-12-31"}))
