import json,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from coverage_gaps import summarize
from coverage_gate import CRITICAL
class CoverageGapTests(unittest.TestCase):
    def fixture(self,covered=80):
        return {"meta":{"branch_coverage":True},"files":{k:{"summary":{"covered_lines":covered,"num_statements":100,"covered_branches":80,"num_branches":100},"missing_lines":[99],"missing_branches":[[1,2]]} for k in CRITICAL}}
    def test_counts_are_weighted_not_averages(self):
        n=len(CRITICAL)
        result=summarize(self.fixture())
        self.assertEqual(result["gaps"]["overall"]["additional_required"],5*n)
        self.assertEqual(result["gaps"]["critical"]["additional_required"],15*n)
        self.assertEqual(result["gaps"]["critical_branches"]["additional_required"],10*n)
        self.assertTrue(result["priority"][0]["critical"])
    def test_release_cli_cannot_claim_targets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);src=root/"coverage.json";src.write_text(json.dumps(self.fixture()))
            args=[sys.executable,str(ROOT/"scripts/coverage_gaps.py"),"--coverage",str(src),"--out",str(root/"gaps.json"),"--require-targets"]
            proc=subprocess.run(args,capture_output=True,text=True,timeout=30)
            self.assertEqual(proc.returncode,2)
            record=json.loads((root/"gaps.json").read_text())
            self.assertEqual(record["status"],"blocked")
            self.assertEqual(len(record["coverage_sha256"]),64)
