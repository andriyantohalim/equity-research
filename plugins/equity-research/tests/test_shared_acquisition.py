import sys,unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import Mock
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from shared_acquisition import acquire_snapshot
from research import read
from test_data_provider import provider
class SharedAcquisitionTests(unittest.TestCase):
    def setUp(self):
        self.d=read(ROOT/"examples/synthetic.json")
        self.seed=deepcopy(self.d);self.seed["financials"]=[];self.seed["prices"]=[]
        # Keep only the minimum schema fields to avoid dependent sections.
        self.seed={k:self.seed[k] for k in ("security","as_of","synthetic","sources","financials","prices","price_basis")}
    def test_dedup_and_authorized_adapters(self):
        good=Mock(return_value=self.d);bad=Mock()
        out,r=acquire_snapshot(self.seed,[provider("a"),provider("b",authorized=False)],{"financials":{"a":good,"b":bad}},["financials","financials"])
        self.assertEqual(out["financials"],self.d["financials"])
        self.assertEqual(self.seed["financials"],[])
        good.assert_called_once();bad.assert_not_called()
        self.assertEqual(r["verification"],"not_independently_verified")
    def test_wrong_identity_blocks(self):
        d=deepcopy(self.d);d["security"]["ticker"]="WRONG"
        with self.assertRaises(ValueError):acquire_snapshot(self.seed,[provider("a")],{"prices":{"a":lambda:d}},["prices"])
