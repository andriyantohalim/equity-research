import sys,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from skill_traceability import check
from evaluate import suite
class TraceabilityTests(unittest.TestCase):
    def test_current_mapping(self):
        d=json.loads((ROOT/"evals/skill-traceability.json").read_text())
        self.assertEqual(check(d,suite())["skills"],50)
        d["skills"][0]["requirements"].pop()
        with self.assertRaises(ValueError):check(d,suite())
