import sys
import unittest
from pathlib import Path
from datetime import datetime,timedelta,timezone
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from corporate_events import calculate
from test_corporate_events import fixture


def study_fixture():
    d=fixture()
    d["events"][0]["available_at"]="2026-01-02T20:00:00Z"
    d["market_study"]={"benchmark":"Synthetic index","price_basis":"split_adjusted","calendar_source_ids":["s"],"sessions":[{"close_at":(datetime(2026,1,1,16,tzinfo=timezone.utc)+timedelta(days=i)).isoformat(),"stock_close":100+i*2,"benchmark_close":100+i,"volume":100,"source_ids":["s"]} for i in range(8)]}
    return d


class EventStudyTests(unittest.TestCase):
    def test_after_close(self):
        d=study_fixture()
        r=calculate(d)["market_study"]["events"][0]["windows"]
        self.assertAlmostEqual(r["1"]["stock_return"],104/102-1)
        self.assertAlmostEqual(r["1"]["excess_return"],104/102-102/101)
        self.assertEqual(r["20"]["status"],"insufficient_sessions")
    def test_exact_close_and_overlap(self):
        d=study_fixture();d["events"][0]["available_at"]="2026-01-02T16:00:00Z"
        self.assertEqual(calculate(d)["market_study"]["events"][0]["windows"]["1"]["status"],"ambiguous_close_timestamp")
        d=study_fixture();e=dict(d["events"][0],id="e2",case_id="c2",available_at="2026-01-03T12:00:00Z")
        d["events"].append(e)
        self.assertEqual(calculate(d)["market_study"]["events"][0]["windows"]["1"]["status"],"confounded")
    def test_unsorted_sessions(self):
        d=study_fixture();d["market_study"]["sessions"].reverse()
        with self.assertRaises(ValueError):calculate(d)

    def test_market_model_identifiability(self):
        from event_study import fit_market_model
        self.assertIsNone(fit_market_model([.01]*60,[.01]*60))
        b=[.01 if i%2 else -.01 for i in range(60)]
        a=[.001+1.5*x for x in b]
        alpha,beta=fit_market_model(a,b)
        self.assertAlmostEqual(alpha,.001)
        self.assertAlmostEqual(beta,1.5)
