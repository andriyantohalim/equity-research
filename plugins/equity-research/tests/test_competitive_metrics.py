import copy
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from research import read, validate, main
from competitive_metrics import calculate, validate_inputs
from competitive_strategy import validate_strategy
from report_model import build_report
from source_guard import targets

class CompetitiveTests(unittest.TestCase):
    def setUp(self):
        self.path=Path(__file__).resolve().parents[1]/"examples/competitive-synthetic.json"
        self.d=read(self.path)
        self.c=self.d["competitive_analysis"]

    def test_benchmark(self):
        self.assertFalse(validate(self.d)["errors"])
        result=calculate(self.d)
        self.assertEqual(result["status"],"available")
        group=result["groups"][-1]
        self.assertEqual(group["peer_count"],3)
        self.assertAlmostEqual(group["statistics"]["median"],.15)
        self.assertEqual(group["statistics"]["subject_rank_desc"],2)
        self.assertAlmostEqual(group["statistics"]["subject_percentile"],2/3)
        self.assertIn("/competitive_analysis/observations/0",targets(self.d))
        self.assertIn("/competitive_analysis/strategy/moat_conclusion",targets(self.d))

    def test_incompatible_and_missing(self):
        self.c["observations"][-1]["basis"]="adjusted"
        groups=calculate(self.d)["groups"]
        self.assertTrue(any(g["peer_count"]==2 and g["statistics"] is None for g in groups))
        self.assertTrue(any(g["subject_value"] is None for g in groups))

    def test_invalid_data(self):
        for key,value in (("available_on","2027-01-01"),("source_ids",["bad"]),("value",float("nan")),("currency","USD"),("ticker","UNKNOWN")):
            d=copy.deepcopy(self.d)
            d["competitive_analysis"]["observations"][0][key]=value
            self.assertTrue(validate_inputs(d),key)
        self.c["observations"].append(copy.deepcopy(self.c["observations"][0]))
        self.assertTrue(validate_inputs(self.d))

    def test_share_and_multiple(self):
        rows=self.c["observations"]
        for r in rows:
            r.update(metric="market_share",value=.4)
        self.assertTrue(validate_inputs(self.d))
        for r in rows:
            r.update(metric="pe",value=-1,session_note="Controlled earlier session")
        self.assertTrue(validate_inputs(self.d))

    def test_strategy_and_report(self):
        self.assertFalse(validate_strategy(self.d))
        report=build_report(self.d)
        detail=next(s for s in report["sections"] if s["title"]=="Competitive Analysis")
        self.assertIn("peer median 0.15",str(detail))
        self.assertEqual(report["rating"],"NO_RATING")
        self.c["strategy"]["moat"][0]["counterevidence"]=""
        self.assertTrue(validate_strategy(self.d))

    def test_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"competitive.json"
            self.assertEqual(main(["competitive","--input",str(self.path),"--out",str(out)]),0)
            self.assertTrue(out.exists())

    def test_workflow_stage(self):
        from workflow import plan, check
        ledger=plan(self.d)
        self.assertIn("competitive",ledger["stages"])
        ledger["stages"]["risk"]={"status":"pass","notes":"Fixture","evidence":["Fixture"]}
        self.assertIn("risk cannot pass before competitive",check(self.d,ledger)["issues"])
        del self.d["competitive_analysis"]
        self.assertNotIn("competitive",plan(self.d)["stages"])

    def test_legacy(self):
        del self.d["competitive_analysis"]
        self.assertEqual(calculate(self.d)["status"],"unavailable")
        self.assertFalse(validate(self.d)["errors"])

if __name__=="__main__":
    unittest.main()
