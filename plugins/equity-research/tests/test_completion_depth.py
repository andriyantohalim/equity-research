import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"scripts"))
from research import read
from research_completion import assess
class CompletionDepthTests(unittest.TestCase):
    def test_missing_quantitative_requirements(self):
        d=read(ROOT/"examples/synthetic.json")
        r=assess(d);rows={x["section"]:x for x in r["sections"]}
        self.assertIn("8 recent standalone quarters", " ".join(rows["fundamental"]["gaps"]))
        self.assertIn("504 price sessions"," ".join(rows["technical"]["gaps"]))
        self.assertIn("quantitative peer group"," ".join(rows["competitive"]["gaps"]))
        self.assertEqual(r["readiness"],"limited_brief")
        self.assertNotEqual(rows["technical"]["status"],"covered")
