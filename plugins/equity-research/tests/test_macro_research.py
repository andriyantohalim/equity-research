"""Synthetic macro regression tests; no network or source-verification claims."""
import copy
import sys
import tempfile
import unittest
from datetime import datetime,timedelta,timezone
from pathlib import Path

SCRIPTS=Path(__file__).resolve().parents[1]/"scripts"
sys.path.insert(0,str(SCRIPTS))
import macro_data as md
import economic_calendar as ec
import macro_correlation as mc
import macro_event_study as es
import market_regime as mr
import macro_charts as charts

SOURCE="https://example.com/synthetic"
CUTOFF="2025-06-30T23:59:59+00:00"

def obs(series,period,value,available):
    return {"series":series,"period":period,"value":value,"available_at":available,"unit":md.SERIES[series][1],"source":SOURCE}

def event(id="release",status="completed",kind="cpi",when="2025-03-12T08:30:00-04:00"):
    e={"id":id,"kind":kind,"scope":"economic","status":status,"scheduled_at":when,"known_at":"2025-03-01T00:00:00+00:00","source":SOURCE,"subject":"US"}
    if status=="completed":
        e.update(released_at=when,actual=3.0,consensus=2.5,consensus_at="2025-03-11T00:00:00+00:00",consensus_source=SOURCE,actual_source=SOURCE,unit="percent")
    return e

class DataTests(unittest.TestCase):
    def setUp(self):
        self.d={"as_of":CUTOFF,"observations":[obs("UNRATE","2025-01-01",4.1,"2025-02-07T13:30:00+00:00"),obs("UNRATE","2025-01-01",4.2,"2025-03-07T13:30:00+00:00")]}
    def test_vintage(self):
        self.assertEqual(md.snapshot(self.d,"2025-02-20T00:00:00+00:00")[0]["value"],4.1)
        self.assertEqual(md.snapshot(self.d)[0]["value"],4.2)
    def test_reject_future_and_duplicates(self):
        for patch in ({"available_at":"2025-07-01T00:00:00+00:00"},{"unit":"USD"},{"value":float("nan")},{"source":"https://user:secret@example.com"},{"available_at":"2025-03-07T13:30:00"}):
            d=copy.deepcopy(self.d)
            d["observations"][0].update(patch)
            with self.assertRaises(ValueError): md.validate(d)
        d=copy.deepcopy(self.d);d["observations"].append(d["observations"][0])
        with self.assertRaises(ValueError): md.validate(d)
    def test_csv(self):
        with tempfile.TemporaryDirectory() as t:
            f=Path(t)/"rows.csv"
            f.write_text("series,period,available_at,value,unit,source\nUNRATE,2025-01-01,2025-02-07T13:30:00+00:00,4.1,percent,"+SOURCE+"\n")
            self.assertEqual(md.import_csv(f,CUTOFF)["observations"][0]["value"],4.1)

class CalendarTests(unittest.TestCase):
    def test_dst_and_consensus(self):
        a=event("summer","confirmed",when="2025-07-10T08:30:00-04:00")
        b=event("winter","confirmed",when="2025-01-10T08:30:00-05:00")
        b["known_at"]="2024-12-01T00:00:00+00:00"
        r=ec.calendar({"as_of":CUTOFF,"events":[a,event()]},"economic")
        self.assertIn("T20:30:00",r["upcoming"][0]["local_time"])
        self.assertAlmostEqual(r["completed"][0]["surprise"],.5)
        r=ec.calendar({"as_of":"2025-01-01T00:00:00+00:00","events":[b]},"economic")
        self.assertIn("T21:30:00",r["upcoming"][0]["local_time"])
    def test_missing_consensus_is_not_zero(self):
        e=event()
        for k in ("consensus","consensus_at","consensus_source"): del e[k]
        r=ec.calendar({"as_of":CUTOFF,"events":[e]},"economic")
        self.assertIsNone(r["completed"][0]["surprise"])
    def test_reject_lookahead(self):
        for patch in ({"consensus_at":"2025-03-12T09:00:00-04:00"},{"released_at":"2025-07-01T00:00:00+00:00"},{"known_at":"2025-07-01T00:00:00+00:00"},{"scope":"equity"}):
            e=event();e.update(patch)
            with self.assertRaises(ValueError): ec.validate({"as_of":CUTOFF,"events":[e]})
    def test_date_only_schedule(self):
        e=event("date-only","confirmed",when=None)
        e["scheduled_date"]="2025-07-15"
        r=ec.calendar({"as_of":CUTOFF,"events":[e]},"economic")
        self.assertEqual(r["upcoming"][0]["scheduled_date"],"2025-07-15")
        self.assertIsNone(r["upcoming"][0]["local_time"])
    def test_scope_estimates_cancelled(self):
        e=event("earn","estimated","earnings_release","2025-07-10T16:00:00-04:00");e.update(scope="equity",subject="SYNTH")
        c=dict(e,id="cancel",status="cancelled")
        r=ec.calendar({"as_of":CUTOFF,"events":[e,c]},"equity")
        self.assertEqual([x["id"] for x in r["upcoming"]],["earn"])

def pairs(n=70):
    start=datetime(2024,1,1,tzinfo=timezone.utc)
    rows=[]
    for i in range(n):
        a=start+timedelta(days=i);b=a+timedelta(days=1)
        rows.append({"start":a.isoformat(),"end":b.isoformat(),"available_at":b.isoformat(),"x":i%10,"return":(i%10)*.01,"macro_source":SOURCE,"market_source":SOURCE})
    return {"as_of":CUTOFF,"benchmark":"SYNTH INDEX","indicator":"SYNTH CHANGE","frequency":"daily","transform":"change","unit":"percent","pairs":rows}

class CorrelationTests(unittest.TestCase):
    def test_perfect_and_rolling(self):
        r=mc.calculate(pairs())
        self.assertAlmostEqual(r["overall"]["pearson"],1)
        self.assertAlmostEqual(r["overall"]["spearman"],1)
        self.assertAlmostEqual(r["overall"]["slope"],.01)
        self.assertEqual(len(r["rolling_observations"]["60"]),11)
        self.assertEqual(r["rolling_observations"]["252"],[])
    def test_sparse_constant(self):
        self.assertIsNone(mc.calculate(pairs(5))["overall"]["pearson"])
        p=pairs()
        for r in p["pairs"]:r["x"]=1
        self.assertEqual(mc.calculate(p)["overall"]["status"],"constant_series")
    def test_overlap_future(self):
        p=pairs();p["pairs"].append(p["pairs"][0])
        with self.assertRaises(ValueError):mc.calculate(p)
        p=pairs();p["pairs"][0]["available_at"]="2025-07-01T00:00:00+00:00"
        with self.assertRaises(ValueError):mc.calculate(p)
    def test_heatmap(self):
        r=mc.calculate(pairs())
        self.assertEqual(charts.matrix([r])[2][("SYNTH CHANGE","SYNTH INDEX")][1],70)
        with self.assertRaises(ValueError):charts.matrix([r,r])

class EventTests(unittest.TestCase):
    def payload(self,events):
        days=[11,12,13,14,17,18,19]
        sessions=[{"close_at":f"2025-03-{d:02d}T16:00:00-04:00","instrument_close":100+i*2,"benchmark_close":100+i,"instrument_source":SOURCE,"benchmark_source":SOURCE} for i,d in enumerate(days)]
        return {"calendar":{"as_of":CUTOFF,"events":events},"instrument":"SYNTH","benchmark":"SYNTH INDEX","price_basis":"total_return_adjusted","sessions":sessions,"session_source":SOURCE}
    def test_holiday_weekend_and_after_close(self):
        r=es.calculate(self.payload([event()]))["events"][0]["windows"]
        self.assertAlmostEqual(r["1"]["excess_return"],.01)
        self.assertIn("2025-03-18",r["5"]["end"])
        e=event(when="2025-03-12T17:00:00-04:00")
        r=es.calculate(self.payload([e]))["events"][0]["windows"]["1"]
        self.assertIn("2025-03-13",r["end"])
    def test_overlap_and_insufficient(self):
        e=event("other",when="2025-03-13T08:30:00-04:00")
        r=es.calculate(self.payload([event(),e]))["events"][0]["windows"]
        self.assertEqual(r["5"]["status"],"confounded")
        d=self.payload([event()]);d["sessions"]=d["sessions"][:2]
        self.assertEqual(es.calculate(d)["events"][0]["windows"]["5"]["status"],"insufficient_sessions")
    def test_exact_close(self):
        r=es.calculate(self.payload([event(when="2025-03-12T16:00:00-04:00")]))["events"][0]
        self.assertEqual(r["windows"]["1"]["status"],"ambiguous_close_timestamp")

class RegimeTests(unittest.TestCase):
    def test_expansion_disinflation(self):
        rows=[obs("GDPC1","2024-01-01",100,"2024-04-30T00:00:00+00:00"),obs("GDPC1","2025-01-01",103,"2025-04-30T00:00:00+00:00"),obs("PCEPILFE","2024-05-01",100,"2024-06-30T00:00:00+00:00"),obs("PCEPILFE","2025-05-01",103,"2025-06-29T00:00:00+00:00"),obs("PCEPILFE","2024-02-01",100,"2024-03-31T00:00:00+00:00"),obs("PCEPILFE","2025-02-01",104,"2025-03-31T00:00:00+00:00")]
        self.assertEqual(mr.classify({"as_of":CUTOFF,"observations":rows})["regime"],"expansion_disinflation")
        self.assertEqual(mr.classify({"as_of":CUTOFF,"observations":[]})["regime"],"unknown")

if __name__=="__main__":
    unittest.main()
