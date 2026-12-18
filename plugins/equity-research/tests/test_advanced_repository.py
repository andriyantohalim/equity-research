"""Repository-level integration smoke tests. Run with the full checkout."""
import datetime as dt
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from research import read, write, validate, main
from report_model import build_report
from source_guard import targets
from publication import report_guard
from workflow import stages_for, STAGES


class RepositoryAdvancedTests(unittest.TestCase):
    def fixture(self):
        d=read(Path(__file__).resolve().parents[1]/"examples"/"synthetic.json")
        r=[x for x in d["financials"] if x["period_type"]=="annual"][-1]
        end=dt.date.fromisoformat(r["period_end"])
        start=end.replace(month=1,day=1) if end.month==12 else end-dt.timedelta(days=364)
        d["advanced_analysis"]={"capital_allocation":{
            "currency":d["security"]["currency"],"sector":"operating","basis":"FY","basis_note":"Synthetic smoke",
            "available_on":d["as_of"],"source_ids":[r["source_id"]],"rows":[{
                "date":r["period_end"],"period_start":start.isoformat(),"available_on":r["available_on"],
                "source_ids":[r["source_id"]],"cfo":r.get("cfo"),"capex":r.get("capex")} ]}}
        return d
    def test_cli_report_and_source_receipts(self):
        d=self.fixture()
        self.assertFalse(validate(d)["errors"])
        model=build_report(d)
        self.assertEqual(model["rating"],"NO_RATING")
        self.assertEqual(model["advanced_analysis"]["capital_allocation"]["status"],"assessed")
        self.assertTrue(any(s["title"]=="Capital Allocation Analysis" for s in model["sections"]))
        self.assertIn("/advanced_analysis/capital_allocation/rows/0",targets(d))
        self.assertIn("Missing detailed Capital Allocation Analysis",report_guard(d,None,{}))
        self.assertIn("advanced_analysis",stages_for(d)["thesis"])
        self.assertEqual(stages_for({}),STAGES)
        with TemporaryDirectory() as tmp:
            p=Path(tmp)
            write(p/"input.json",d)
            self.assertEqual(main(["advanced-analysis","--input",str(p/"input.json"),"--out",str(p/"output.json")]),0)
            result=read(p/"output.json")
            self.assertEqual(result["data"]["capital_allocation"]["status"],"assessed")
    def test_wrong_currency_blocks(self):
        d=self.fixture()
        d["advanced_analysis"]["capital_allocation"]["currency"]="ZZZ"
        self.assertTrue(validate(d)["errors"])
    def test_sector_publication_block(self):
        d=self.fixture()
        d["security"]["analytics_profile"]="financial"
        x=d.pop("advanced_analysis")["capital_allocation"]
        x.update(sector="bank",rows=[])
        d["advanced_analysis"]={"bank":x}
        self.assertFalse(validate(d)["errors"])
        self.assertIn("Sector-specific diagnostics do not authorize operating-company FCFF publication",report_guard(d,None,{}))
