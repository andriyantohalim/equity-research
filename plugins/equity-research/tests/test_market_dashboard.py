import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from market_dashboard import calculate

class MarketDashboardTests(unittest.TestCase):
    def test_no_data(self):
        self.assertEqual(calculate([]),{})
    def test_return_windows_and_sources(self):
        p=[{"date":str(i),"close":100+i,"low":99+i,"high":101+i,"source_id":str(i)} for i in range(6)]
        r=calculate(p)
        self.assertAlmostEqual(r["returns"][5],.05)
        self.assertAlmostEqual(r["returns"][1],105/104-1)
        self.assertEqual(set(r["returns"]),{1,5})
        self.assertEqual(set(r["source_ids"]),{"0","4","5"})
        self.assertIsNone(r["range"])
    def test_trailing_observed_range(self):
        p=[{"date":str(i),"close":100+i,"low":99+i,"high":101+i,"source_id":"p"} for i in range(253)]
        r=calculate(p)
        self.assertEqual(r["range"],(100,353))
        self.assertAlmostEqual(r["returns"][252],2.52)
