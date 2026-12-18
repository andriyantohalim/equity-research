import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from financial_trends import cagr
class TrendTests(unittest.TestCase):
    def test_cagr(self):
        rows=[{"period_end":"2023-12-31","revenue":100},{"period_end":"2024-12-31","revenue":121}]
        self.assertAlmostEqual(cagr(rows,"revenue"),.21)
        rows[1]["period_end"]="2025-12-31"
        self.assertIsNone(cagr(rows,"revenue"))
        rows[1]["period_end"]="2024-12-31"
        rows[1]["revenue"]=-1
        self.assertIsNone(cagr(rows,"revenue"))
