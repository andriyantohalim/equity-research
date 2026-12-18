import sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from benchmark_execute import run
from benchmark import read as suite_read,SUITE
from research import read,write

class BenchmarkExecutionTests(unittest.TestCase):
    def test_missing_and_synthetic_never_certified(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); inputs=root/"inputs"; inputs.mkdir()
            suite=suite_read(SUITE)
            d=read(ROOT/"examples/synthetic.json")
            d["security"]["ticker"]="NVDA"
            write(inputs/"NVDA.json",d)
            def forbidden(*args):self.fail("Synthetic or missing input rendered")
            result=run(suite,"a"*40,d["as_of"],inputs,root/"out",render=forbidden)
            self.assertEqual(len(result["cases"]),20)
            self.assertEqual(result["cases"][0]["status"],"blocked_input_or_artifact")
            self.assertEqual(result["cases"][1]["status"],"missing_snapshot")
            self.assertEqual(suite_read(root/"out/benchmark-score.json")["status"],"blocked")
            self.assertTrue(all(row["reviewer"] is None for row in suite_read(root/"out/benchmark-run.json")["results"]))
    def test_disjoint_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            with self.assertRaises(ValueError):
                run(suite_read(SUITE),"a"*40,"2026-01-01",root,root/"out")
