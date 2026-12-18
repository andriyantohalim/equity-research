from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research import read,validate
from metric_registry import missing_inputs
from source_guard import targets

class ObservationsTests(unittest.TestCase):
    def test_events_and_macro(self):
        d=read(ROOT/"examples/synthetic.json")
        d["schema_version"]=2
        d["events"]=[{"id":"e1","category":"earnings","title":"Synthetic scheduled earnings","event_date":"2026-03-01","available_on":d["as_of"],"state":"scheduled","source_ids":["fixture"]}]
        d["macro_observations"]=[{"id":"m1","indicator":"synthetic rate","geography":"US","period_end":"2025-12-31","available_on":d["as_of"],"value":.03,"unit":"decimal","kind":"actual","source_ids":["fixture"]}]
        self.assertFalse(validate(d)["errors"])
        self.assertIn("/events/0",targets(d))
        d["events"][0]["state"]="occurred"
        self.assertEqual(validate(d)["status"],"blocked")
    def test_missing_metric_dependency(self):
        self.assertEqual(missing_inputs("gross_margin",{"revenue":100,"gross_profit":50},{}),[])
        self.assertEqual(missing_inputs("net_margin",{"revenue":100},{}),["net_income"])
