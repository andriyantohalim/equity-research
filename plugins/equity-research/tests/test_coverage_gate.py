import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from coverage_gate import assess,CRITICAL

class CoverageGateTests(unittest.TestCase):
    def fixture(self,covered=90):
        return {"files":{k:{"summary":{"covered_lines":covered,"num_statements":100}} for k in CRITICAL}}
    def test_weighted_and_threshold(self):
        data=self.fixture()
        self.assertEqual(assess(data)["status"],"pass")
        data["files"]["other.py"]={"summary":{"covered_lines":0,"num_statements":1000}}
        self.assertEqual(assess(data)["blocked"],["overall"])
        self.assertEqual(assess(self.fixture(79))["blocked"],["critical"])
    def test_missing_and_invalid(self):
        d=self.fixture();del d["files"][CRITICAL[0]]
        with self.assertRaises(ValueError):assess(d)
        d=self.fixture(101)
        with self.assertRaises(ValueError):assess(d)
