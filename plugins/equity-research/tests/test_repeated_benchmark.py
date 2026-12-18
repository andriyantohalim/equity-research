import sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from repeated_benchmark import run
from benchmark import read,SUITE
class RepeatedBenchmarkTests(unittest.TestCase):
    def test_three_missing_inventories_are_blocked(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);inputs=[root/str(i) for i in range(3)]
            for p in inputs:p.mkdir()
            r=run(read(SUITE),"a"*40,"2026-01-01",inputs,root/"out")
            self.assertEqual(len(r["cases"]),20)
            self.assertTrue(all(x["comparison"]=="blocked" for x in r["cases"]))
            self.assertEqual(r["status"],"blocked")
            with self.assertRaises(ValueError):run(read(SUITE),"a"*40,"2026-01-01",[inputs[0]]*3,root/"out2")
