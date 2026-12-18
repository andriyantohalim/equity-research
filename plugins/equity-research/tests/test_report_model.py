import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from research import read, validate
from report_model import build_report, FRONT, DETAIL
from thesis import DISCLAIMER

class ReportModelTests(unittest.TestCase):
    def setUp(self):
        self.d=read(Path(__file__).resolve().parents[1]/"examples/synthetic.json")
    def test_front_and_details_order(self):
        model=build_report(self.d)
        names=[s["title"] for s in model["sections"]]
        self.assertEqual(tuple(names[:5]),FRONT)
        expected=[title for key,title,_ in DETAIL if key!="corporate_events"]
        self.assertEqual(names[5:5+len(expected)],expected)
        self.assertNotIn(DISCLAIMER,model["sections"][4]["paragraphs"])
        self.assertEqual(model["sections"][-1]["paragraphs"],[DISCLAIMER])
        self.assertEqual(model["rating"],"NO_RATING")
        self.assertIn("SYNTHETIC",model["sections"][0]["paragraphs"][0])
    def test_summary_sources(self):
        self.d["executive_summary"]=[{"text":"Synthetic summary","kind":"opinion","source_ids":["fixture"]}]
        self.assertFalse(validate(self.d)["errors"])
        self.assertIn("Synthetic summary",str(build_report(self.d)["sections"][0]))
        self.d["executive_summary"][0]["source_ids"]=["fake"]
        self.assertTrue(validate(self.d)["errors"])
    def test_detail_id_and_legacy(self):
        self.d["sections"]=[{"title":"Custom name","section_id":"fundamental","claims":[{"kind":"fact","text":"Fixture fact","source_ids":["fixture"]}]}]
        model=build_report(self.d)
        self.assertIn("Fixture fact",str(model["sections"][6]))
        self.d["sections"][0]["section_id"]="bad"
        self.assertTrue(validate(self.d)["errors"])
    def test_valuation_is_explicit(self):
        model=build_report(self.d)
        detail=next(x for x in model["sections"] if x["title"]=="Valuation Analysis")
        self.assertIn("DCF EV",str(detail))
        self.assertIn("Observed market cap, EV and multiples unavailable",str(detail))
        self.assertIn("PV terminal value",str(detail))

    def test_reviewed_full_report_requires_matching_ledger(self):
        from test_thesis import ThesisTests
        from thesis import evaluate
        from workflow import plan, STAGES
        fixture=ThesisTests()
        d=fixture.fixture()  # Controlled simulation of reviewed inputs, not real research.
        source=[d["prices"][-1]["source_id"]]
        d["executive_summary"]=[{"text":"Fixture synthesis","kind":"opinion","source_ids":source}]
        d["sections"]=[{"section_id":key,"title":title,"claims":[{"text":"Fixture detail","kind":"fact","source_ids":source}]} for key,title,_ in DETAIL]
        d["market_valuation"]={"currency":d["security"]["currency"],"price_date":d["as_of"],
            "balance_date":"2025-01-01","earnings_period_end":"2025-01-01","available_on":d["as_of"],
            "latest_completed_session_verified":True,"shares_outstanding":100,
            "cash":100,"debt":300,"preferred_equity":0,"noncontrolling_interest":0,"other_nonoperating_assets":0,
            "earnings_basis":"FY","source_ids":source,"basis_note":"Controlled fixture"}
        fixture.approve(d)
        self.assertNotIn("reviewed_candidate",evaluate(d))
        self.assertEqual(evaluate(d)["candidate"],"NO_RATING")
        self.assertEqual(build_report(d)["rating"],"NO_RATING")
        ledger=plan(d)
        for key in STAGES:
            ledger["stages"][key]={"status":"pass","notes":"Fixture","evidence":["Fixture"]}
        self.assertEqual(build_report(d,ledger)["rating"],"NO_RATING")
        self.assertIn("Trusted independent review attestation missing",build_report(d,ledger)["issues"])
        d["executive_summary"][0]["text"]="Modified after approval"
        self.assertEqual(build_report(d,ledger)["rating"],"NO_RATING")

    def test_industry_section_and_legacy_missing(self):
        self.d["sections"]=[{"title":"Industry outlook","section_id":"industry","claims":[{"kind":"fact","text":"Synthetic industry observation","source_ids":["fixture"]}]}]
        self.assertFalse(validate(self.d)["errors"])
        model=build_report(self.d)
        names=[s["title"] for s in model["sections"]]
        self.assertLess(names.index("Business Analysis"),names.index("Industry Analysis"))
        self.assertLess(names.index("Industry Analysis"),names.index("Competitive Analysis"))
        self.assertIn("Synthetic industry observation",str(model["sections"][names.index("Industry Analysis")]))
        self.assertEqual(model["rating"],"NO_RATING")
        self.d["sections"]=[]
        model=build_report(self.d)
        self.assertIn("unavailable",str(next(s for s in model["sections"] if s["title"]=="Industry Analysis")).lower())
