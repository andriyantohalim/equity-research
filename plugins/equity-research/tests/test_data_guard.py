import sys
import datetime as dt
import unittest
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from data_guard import freshness_guard, completeness_guard
from guardrail_engine import load_policy
from research import read

class DataGuardTests(unittest.TestCase):
    def setUp(self):
        self.d=read(Path(__file__).resolve().parents[1]/"examples/synthetic.json")
        self.p=load_policy()
    def test_incomplete_and_unsupported(self):
        self.assertTrue(completeness_guard(self.d,{},self.p))
        self.assertTrue(freshness_guard(self.d,{},self.p))
    def test_calendar_before_close_and_missing_session(self):
        self.d["security"]["exchange"]="NASDAQ"
        self.d["as_of"]="2026-01-05"
        self.p["data"]["minimum_price_sessions"]=2
        self.d["prices"]=[{"date":"2025-12-31"},{"date":"2026-01-02"}]
        utc=dt.timezone.utc
        schedule=[(dt.date(2025,12,31),dt.datetime(2025,12,31,21,tzinfo=utc)),
                  (dt.date(2026,1,2),dt.datetime(2026,1,2,21,tzinfo=utc)),
                  (dt.date(2026,1,5),dt.datetime(2026,1,5,21,tzinfo=utc))]
        ledger={"market_session":{"calendar":"NASDAQ","as_of_timestamp":"2026-01-05T18:00:00Z","last_completed_session":"2026-01-02","corporate_actions_verified":True,"split_events":[]}}
        with patch("data_guard.session_schedule",return_value=schedule):
            self.assertEqual(freshness_guard(self.d,ledger,self.p),[])
            ledger["market_session"]["as_of_timestamp"]="2026-01-05T22:00:00Z"
            self.assertTrue(freshness_guard(self.d,ledger,self.p))
