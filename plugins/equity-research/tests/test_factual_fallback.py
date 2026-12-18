import json,sys,tempfile,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from factual_fallback import brief,LABEL

def sample():
    facts={"security":{"issuer":"Synthetic Example","ticker":"DEMO","exchange":"TEST"},"as_of":"2026-01-05",
           "observations":[{"metric":"revenue","period_end":"2025-12-31","published_on":"2026-01-05","value":1000,"unit":"USD","source_url":"https://example.com/filing"}]}
    return facts,{"status":"blocked","recovery":"approval_required","host_acceptance":"not_established"}

class FallbackTests(unittest.TestCase):
    def test_factual_only(self):
        f,b=sample();text=brief(f,b)
        self.assertIn(LABEL,text);self.assertIn("1000 USD",text)
        self.assertNotIn("Investment thesis",text)
        for bad in (dict(f,thesis="should buy"),dict(f,observations=[dict(f["observations"][0],metric="dcf")]),dict(f,observations=[dict(f["observations"][0],published_on="2026-01-06")]),dict(f,observations=[dict(f["observations"][0],source_url="https://example.com?api_key=secret")])):
            with self.assertRaises(ValueError):brief(bad,b)
        with self.assertRaises(ValueError):brief(f,dict(b,status="ready"))
    def test_cli_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);f,b=sample()
            (root/"facts.json").write_text(json.dumps(f));(root/"blocked.json").write_text(json.dumps(b))
            out=root/"brief.md"
            cmd=[sys.executable,str(ROOT/"scripts/factual_fallback.py"),"--facts",str(root/"facts.json"),"--bootstrap",str(root/"blocked.json"),"--out",str(out)]
            run=subprocess.run(cmd,capture_output=True,text=True,timeout=30)
            self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(json.loads(run.stdout)["execution_level"],"skills_guided_only")
            self.assertIn(LABEL,out.read_text())
            verified=subprocess.run(cmd+["--verify"],capture_output=True,text=True,timeout=30)
            self.assertEqual(verified.returncode,0,verified.stdout)
            self.assertEqual(json.loads(verified.stdout)["delivery_state"],"verified_factual_brief")
            self.assertEqual(subprocess.run(cmd,capture_output=True,timeout=30).returncode,2)
            out.write_text(out.read_text()+"\nInvestment thesis")
            self.assertEqual(subprocess.run(cmd+["--verify"],capture_output=True,timeout=30).returncode,2)
