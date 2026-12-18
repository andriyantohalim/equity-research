from pathlib import Path
import sys
import unittest
import tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research import read,write,validate,main
from schema_migration import migrate
from schema_validator import validate_contract
from availability import record
from report_model import build_report

class V2PipelineTests(unittest.TestCase):
    def test_migration_and_v2_run(self):
        original=read(ROOT/"examples/synthetic.json")
        d=migrate(original)
        self.assertNotIn("schema_version",original)
        self.assertEqual(d["schema_version"],2)
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)
            write(path/"input.json",d)
            self.assertEqual(main(["run","--input",str(path/"input.json"),"--out",str(path/"run")]),0)
            for f in (path/"run").glob("*.json"):
                if f.name!="validation.json":
                    self.assertEqual(validate_contract("common/skill-result.schema.json",read(f)),[],f.name)
        model=build_report(d)
        self.assertEqual(model["rating"],"NO_RATING")
        self.assertEqual(validate_contract("report.schema.json",model),[])

    def test_metric_gap(self):
        d=migrate(read(ROOT/"examples/synthetic.json"))
        d["financials"][0]["revenue"]=None
        d["data_availability"]={"datasets":{},"metric_gaps":{"/financials/0/revenue":record("not_disclosed","Not disclosed")}}
        self.assertEqual(validate(d)["status"],"partial")
        d["financials"][0]["revenue"]=1
        self.assertEqual(validate(d)["status"],"blocked")
