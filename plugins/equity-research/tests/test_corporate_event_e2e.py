"""Synthetic CLI, canonical report and chart integration."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research import read, validate
from schema_migration import migrate
from report_model import build_report
from schema_validator import validate_contract
from source_guard import targets
from corporate_event_charts import chart_specs
from report_charts import chart_section, save_chart
from test_corporate_events import fixture
from test_transaction_analysis import add


class CorporateE2ETests(unittest.TestCase):
    def test_cli_to_canonical_report(self):
        d=migrate(read(ROOT/"examples/synthetic.json"))
        ledger=fixture()
        source=d["sources"][0]
        # Use the existing synthetic snapshot cutoff and a matching source.
        date=d["as_of"]
        at=date+"T00:00:00Z"
        ledger.update(issuer=d["security"]["issuer"],currency=d["security"]["currency"],as_of=date+"T23:59:59Z")
        ledger["sources"]=[{"id":source["id"],"url":source["url"],"available_at":at}]
        event=ledger["events"][0]
        event.update(kind="layoffs",available_at=at,announced_at=at,source_ids=[source["id"]])
        add(event,employees_affected=2000,annual_cost_per_employee=120000,annual_offset_costs=40000000,one_time_cash_cost=150000000)
        for v in event["observations"].values():v["source_ids"]=[source["id"]]
        d["corporate_events"]=ledger
        self.assertFalse(validate(d)["errors"])
        self.assertIn("/corporate_events",targets(d))
        model=build_report(d)
        self.assertEqual(model["rating"],"NO_RATING")
        sec=next(s for s in model["sections"] if s["title"]=="Corporate Developments and Strategic Changes")
        self.assertTrue(any("net annual workforce savings" in x for x in sec["paragraphs"]))
        # Full diagnostic analysis must not leak into a separately selected scope.
        from capability_gate import configure
        from scoped_report import build_scoped_report, scope_for
        scoped=build_scoped_report(d,configure("standard_research",["fundamentals"],scope_for(d)))
        self.assertNotIn("## Corporate Developments and Strategic Changes",scoped)
        self.assertNotIn("## Technical Analysis",scoped)
        self.assertNotIn("## Valuation Analysis",scoped)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); inp=root/"ledger.json"; out=root/"result.json"
            inp.write_text(json.dumps(ledger),encoding="utf-8")
            subprocess.run([sys.executable,str(ROOT/"scripts/corporate_events.py"),"--input",str(inp),"--out",str(out)],check=True)
            calculated=json.loads(out.read_text())
            self.assertFalse(validate_contract("outputs/corporate-events.schema.json",calculated))
            self.assertEqual(calculated["impacts"][0]["metrics"]["net_annual_workforce_savings"]["value"],200000000)
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
            specs=list(chart_specs(d,plt,lambda *args:None,lambda _: "Synthetic"))
            self.assertTrue(specs)
            for name,make in specs:
                self.assertEqual(chart_section(name),sec["title"])
                save_chart(plt,root/name,make)
                self.assertGreater((root/name).stat().st_size,100)
        # Exercise the real combined chart pipeline, including the V3 manifest.
        from render import charts
        from chart_provenance import sources
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            result=charts(d,root)
            self.assertFalse(result["errors"],result)
            timeline=root/"corporate-timeline.png"
            self.assertTrue(timeline.is_file())
            self.assertEqual(sources(timeline,d),[source["id"]])
        d["corporate_events"]["currency"]="ZZZ"
        self.assertTrue(validate(d)["errors"])
