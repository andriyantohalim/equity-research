import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from market_coverage import coverage,price_request

class MarketCoverageTests(unittest.TestCase):
    def test_empty_and_short(self):
        d={"as_of":"2026-12-12","prices":[]}
        self.assertIsNone(coverage(d)["age_days"])
        d["prices"]=[{"date":"2026-12-10","source_id":"p"}]
        r=coverage(d)
        self.assertEqual(r["age_days"],2)
        self.assertFalse(r["history_sufficient"])
        self.assertFalse(r["latest_session_verified"])
        self.assertEqual(r["source_ids"],["p"])
    def test_duplicate_future_and_unsorted(self):
        for dates in (["2026-12-10"]*2,["2026-12-13"],["2026-12-11","2026-12-10"]):
            with self.assertRaises(ValueError):
                coverage({"as_of":"2026-12-12","prices":[{"date":d,"source_id":"p"} for d in dates]})
    def test_acquisition_target(self):
        r=price_request("2026-12-12")
        self.assertEqual(r["target_sessions"],504)
        self.assertEqual(r["fields"],["date","open","high","low","close","volume"])
        self.assertTrue(r["require_price_basis"])
