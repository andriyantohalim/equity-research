import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from risk_reward import evaluate
class FlagsTests(unittest.TestCase):
    def test_conflict(self):
        d={"altman":{"classification":"distress","value":1,"source_ids":["x"]}}
        f={"piotroski":{"value":9,"source_ids":["x"]}}
        self.assertEqual([x["kind"] for x in evaluate(d,{},f,{})],["risk","strength"])
    def test_empty(self):
        self.assertEqual(evaluate({},{},{},{}),[])
