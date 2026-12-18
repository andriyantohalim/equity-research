import json,sys,tempfile,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from debug_config import configure,validate
class DebugConfigTests(unittest.TestCase):
    def test_exact_config(self):
        c=configure("both","copilot","session",["fundamentals"])
        self.assertEqual(validate(c),c)
        for bad in (dict(c,mode="automatic"),dict(c,commands=["report"]),dict(c,secret="private"),dict(c,format="pdf")):
            with self.assertRaises(ValueError):validate(bad)
    def test_cli_configure_and_collect(self):
        with tempfile.TemporaryDirectory() as tmp:
            c=Path(tmp)/"config.json";out=Path(tmp)/"result.json"
            cli=[sys.executable,str(ROOT/"scripts/debug_cli.py")]
            args=cli+["configure","--mode","debug","--host","copilot","--scope","host_only","--out",str(c)]
            self.assertEqual(subprocess.run(args,capture_output=True,timeout=60).returncode,0)
            self.assertEqual(subprocess.run(args,capture_output=True,timeout=60).returncode,2)
            run=subprocess.run(cli+["collect","--config",str(c),"--out",str(out)],capture_output=True,timeout=60)
            self.assertEqual(run.returncode,0,run.stderr)
            result=json.loads(out.read_text())
            self.assertEqual(result["host_acceptance"],"not_established")
            self.assertNotIn(str(ROOT),out.read_text())
