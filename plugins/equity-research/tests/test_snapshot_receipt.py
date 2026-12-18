import copy,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research import read
from snapshot_receipt import receipt,verify

class SnapshotReceiptTests(unittest.TestCase):
    def test_exact_snapshot_and_implementation_binding(self):
        d=read(ROOT/"examples/synthetic.json")
        r=receipt(d,model_id="synthetic-test-model")
        self.assertTrue(verify(d,r))
        self.assertEqual(r["independent_review"],"not_established")
        changed=copy.deepcopy(d);changed["prices"][0]["volume"]+=1
        with self.assertRaises(ValueError):verify(changed,r)
        with self.assertRaises(ValueError):verify(d,{**r,"implementation_sha256":"0"*64})
    def test_invalid_input_rejected(self):
        d=read(ROOT/"examples/synthetic.json");d["prices"][0]["source_id"]="unknown"
        with self.assertRaises(ValueError):receipt(d)
