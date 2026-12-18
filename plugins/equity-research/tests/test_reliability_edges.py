import sys,unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from hypothesis import given,settings,strategies as st
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research import read
from snapshot_receipt import main,receipt
from coverage_gate import assess,CRITICAL
class ReliabilityEdges(unittest.TestCase):
    def test_receipt_cli(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"receipt.json";source=ROOT/"examples/synthetic.json"
            def run(*args):
                with patch.object(sys,"argv",["receipt","--input",str(source),*args]):return main()
            self.assertEqual(run("--out",str(p)),0)
            self.assertEqual(run("--verify",str(p)),0)
            self.assertEqual(run("--out",str(p)),2)
            p.write_text("{}")
            self.assertEqual(run("--verify",str(p)),2)
    @settings(max_examples=12,deadline=None)
    @given(st.sampled_from([""," "*3,True,123,"x"*201]))
    def test_invalid_model(self,value):
        with self.assertRaises(ValueError):receipt(read(ROOT/"examples/synthetic.json"),model_id=value)
    def test_branch_measurement(self):
        d={"meta":{"branch_coverage":True},"files":{k:{"summary":{"covered_lines":90,"num_statements":100,"covered_branches":8,"num_branches":10}} for k in CRITICAL}}
        self.assertEqual(assess(d)["critical_branch_coverage"],80)
