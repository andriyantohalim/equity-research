import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from event_price_charts import select
class EventPriceTests(unittest.TestCase):
    def test_only_occurred_in_sample(self):
        p=[{"date":"2026-12-01"},{"date":"2026-12-10"}]
        e={"id":"a","state":"occurred","event_date":"2026-12-05"}
        d={"prices":p,"events":[e,dict(e,id="b",state="scheduled"),dict(e,id="c",event_date="2026-12-11")]}
        self.assertEqual(select(d),(p,[e]))
    def test_empty_prices(self):
        self.assertEqual(select({"events":[]}),([],[]))
