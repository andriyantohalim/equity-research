import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from listing_reconciliation import reconcile
from research import read
class ListingTests(unittest.TestCase):
    def setUp(self):
        self.d=read(ROOT/"examples/synthetic_full.json")
        day=self.d["prices"][-1]["date"];price=self.d["prices"][-1]["close"]
        self.o=dict(price_date=day,fx_date=day,reporting_currency="TWD",local_currency="TWD",trading_currency="USD",reporting_per_trading=30,local_per_trading=30,shares_per_receipt=5,common_shares=100,local_close=price*6,reported_market_cap=price*20,market_cap_basis="receipt_implied",source_ids=["fixture-full"],earnings=[dict(basis="FY_ESTIMATE",period_end="2025-12-31",available_on=day,eps_reporting_per_common_share=60,reported_pe=price/10)])
    def test_receipt_and_forward_pe(self):
        result=reconcile(self.d,self.o)
        self.assertEqual(result["status"],"consistent")
        self.assertAlmostEqual(result["earnings"][0]["eps_trading_per_receipt"],10)
        self.assertEqual(reconcile(self.d,dict(self.o,reported_market_cap=100))["status"],"blocked")
    def test_unknown_basis_and_stale_fx(self):
        self.assertEqual(reconcile(self.d,dict(self.o,market_cap_basis="unknown"))["status"],"partial")
        with self.assertRaises(ValueError):reconcile(self.d,dict(self.o,fx_date="2024-01-01"))
    def test_local_premium_explained(self):
        o=dict(self.o,local_close=self.o["local_close"]*.9,market_cap_basis="local_listing",reported_market_cap=self.o["reported_market_cap"]*.9)
        result=reconcile(self.d,o)
        self.assertEqual(result["status"],"consistent")
        self.assertAlmostEqual(result["receipt_premium"],1/.9-1)
