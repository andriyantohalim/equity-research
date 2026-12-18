import sys,unittest,json,tempfile,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from synthetic_fixtures import fixture,CASES
from research import validate
class FixtureTests(unittest.TestCase):
    def test_all_cases_valid_and_reproducible(self):
        for case in CASES:
            with self.subTest(case=case):
                a=fixture(case);b=fixture(case)
                self.assertEqual(a,b)
                self.assertTrue(a["snapshot"]["synthetic"])
                self.assertFalse(validate(a["snapshot"])["errors"])
        full=fixture("full")["snapshot"]
        self.assertEqual(len(full["prices"]),600)
        self.assertEqual(len([x for x in full["financials"] if x["period_type"]=="annual"]),5)
        self.assertEqual(len([x for x in full["financials"] if x["period_type"]=="quarter"]),8)
        self.assertEqual(full["prices"][-1]["date"],full["as_of"])
    def test_cli_e2e(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"case.json"
            p=subprocess.run([sys.executable,str(ROOT/"scripts/synthetic_fixtures.py"),"--case","full","--out",str(out)],capture_output=True,text=True,timeout=60)
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertEqual(json.loads(out.read_text()),fixture("full"))
