import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from industry_metrics import cagr, growth, supply_demand_gap


class IndustryMetricsTests(unittest.TestCase):
    def test_growth(self):
        self.assertAlmostEqual(growth(100, 120), .2)
        self.assertAlmostEqual(growth(100, 80), -.2)
        self.assertEqual(growth(100, 0), -1)

    def test_cagr(self):
        self.assertAlmostEqual(cagr(100, 121, 2), .1)
        self.assertAlmostEqual(cagr(100, 81, 2), -.1)

    def test_gap(self):
        self.assertEqual(supply_demand_gap(90, 100), -10)
        self.assertEqual(supply_demand_gap(110, 100), 10)

    def test_invalid(self):
        for start, end in [(0, 1), (-1, 1), (1, -1), (True, 1), (1, float("nan")), (None, 1)]:
            with self.subTest(start=start, end=end), self.assertRaises(ValueError):
                growth(start, end)
        with self.assertRaises(ValueError):
            cagr(100, 120, 0)
        with self.assertRaises(ValueError):
            supply_demand_gap(1, -1)


if __name__ == "__main__":
    unittest.main()
