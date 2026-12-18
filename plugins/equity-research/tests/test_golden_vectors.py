import json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research import fundamentals
class GoldenVectors(unittest.TestCase):
    def test_frozen_expected_financial_values(self):
        d=json.loads((ROOT/"evals/golden-financial-vectors.json").read_text())
        self.assertTrue(d["synthetic"])
        for case in d["cases"]:
            with self.subTest(case=case["id"]):
                row=fundamentals(case["input"])[0]
                for key,value in case["expected"].items():self.assertAlmostEqual(row[key],value,places=12)
