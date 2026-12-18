import json,sys,subprocess,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from golden_qualification import compare,qualify
class GoldenQualificationTests(unittest.TestCase):
    def test_missing_is_not_zero_and_tolerance(self):
        vectors={"synthetic":True,"vectors":[{"engine":"fundamentals","row":0,"expected":{"fcf":0,"roe":None}}]}
        self.assertEqual(compare({"fundamentals":[{"fcf":0,"roe":None}]},vectors)["status"],"pass")
        self.assertEqual(compare({"fundamentals":[{"fcf":0}]},vectors)["status"],"fail")
        self.assertEqual(compare({"fundamentals":[{"fcf":None,"roe":0}]},vectors)["status"],"fail")
    def test_actual_engines_e2e(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"result.json"
            proc=subprocess.run([sys.executable,str(ROOT/"scripts/golden_qualification.py"),"--out",str(out)],capture_output=True,text=True,timeout=300)
            self.assertEqual(proc.returncode,0,proc.stderr+(out.read_text() if out.exists() else ""))
            value=json.loads(out.read_text())
            self.assertEqual(value["status"],"pass")
            self.assertGreaterEqual(value["values_checked"],20)
            self.assertEqual(value,qualify())
