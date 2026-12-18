import json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from performance_budget import assess,BUDGETS
from ci_evidence import collect
class EvidenceTests(unittest.TestCase):
    def benchmark(self):
        return {"synthetic":True,"iterations":3,"phases":{k:{"samples_seconds":[.1,.2,.3],"median_seconds":.2,"max_seconds":.3} for k in BUDGETS}}
    def test_performance_budget(self):
        self.assertEqual(assess(self.benchmark())["status"],"pass")
        d=self.benchmark();d["phases"]["validation"]={"samples_seconds":[1,6,30],"median_seconds":6,"max_seconds":30}
        self.assertEqual(assess(d)["status"],"blocked")
        d["phases"]["validation"]["median_seconds"]=1
        with self.assertRaises(ValueError):assess(d)
    def test_missing_evidence_no_false_pass_or_raw_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/"performance.json").write_text(json.dumps(self.benchmark()))
            (root/"golden-full.json").write_text(json.dumps({"status":"pass","private_path":"/private/secret"}))
            result=collect(root)
            self.assertEqual(result["status"],"incomplete")
            self.assertEqual(result["performance"]["status"],"pass")
            self.assertIn("regression",result["missing"])
            self.assertNotIn("/private/secret",json.dumps(result))
