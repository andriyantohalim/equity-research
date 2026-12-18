import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from financial_health import calculate
from test_beneish import m_fixture
from research import read, write, validate, main
from report_model import build_report
from source_guard import targets
from publication import report_guard


class FinancialHealthIntegrationTests(unittest.TestCase):
    def test_combined_screen(self):
        d=m_fixture()
        r=calculate(d)
        self.assertAlmostEqual(r["beneish"]["score"],-2.48)
        self.assertEqual(r["earnings_quality"]["cash_conversion"],1)
        self.assertEqual(r["earnings_quality"]["cash_flow_accruals_to_assets"],0)
        self.assertNotIn("rating",r)

    def test_exact_evidence_pointers(self):
        d=m_fixture()
        rows=targets(d)
        for path,(value,ids) in rows.items():
            if path.startswith("/financial_health/"):
                node=d
                for key in path.split("/")[1:]:
                    node=node[int(key)] if isinstance(node,list) else node[key]
                self.assertEqual(node,value)
                self.assertEqual(ids,["fixture"])
        self.assertIn("/financial_health/annual/2",rows)

    def test_full_report_and_cli_partial(self):
        d=read(Path(__file__).resolve().parents[1]/"examples"/"synthetic.json")
        d["financial_health"]={"sector":"other","currency":d["security"]["currency"],
            "available_on":d["as_of"],"basis_note":"Synthetic incomplete coverage",
            "source_ids":[d["sources"][0]["id"]],"annual":[]}
        self.assertFalse(validate(d)["errors"])
        model=build_report(d)
        self.assertEqual(model["rating"],"NO_RATING")
        self.assertIsNone(model["financial_health"]["altman"]["score"])
        self.assertTrue(any(s["title"]=="Financial Health and Earnings Quality" for s in model["sections"]))
        self.assertIn("Missing detailed Financial Health and Earnings Quality",report_guard(d,None,{}))
        with TemporaryDirectory() as tmp:
            path=Path(tmp)
            write(path/"input.json",d)
            self.assertEqual(main(["financial-health","--input",str(path/"input.json"),"--out",str(path/"result.json")]),0)
            self.assertTrue((path/"result.json").is_file())

    def test_inconsistent_canonical_inputs_block(self):
        d=m_fixture()
        d["financials"]=[{"period_type":"annual","period_end":"2024-12-31","assets":101}]
        from financial_health import validate_inputs
        self.assertTrue(validate_inputs(d))

    def test_stacked_workflow_stages(self):
        from workflow import stages_for, STAGES
        self.assertEqual(stages_for({}),STAGES)
        stages=stages_for({"competitive_analysis":{},"financial_health":{}})
        self.assertIn("competitive",stages)
        self.assertIn("financial_health",stages)
        for key in ("risk","valuation","thesis"):
            self.assertIn("competitive",stages[key])
            self.assertIn("financial_health",stages[key])
