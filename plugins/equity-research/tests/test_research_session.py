import json,sys,tempfile,unittest,subprocess
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research_session import execute,verify_session
from runtime_profile import doctor
class SessionTests(unittest.TestCase):
    def test_blocked_preflight_retains_record(self):
        with tempfile.TemporaryDirectory() as tmp,patch("research_session.preflight",return_value={"status":"blocked"}),patch("research_session.run_research") as run:
            dest=Path(tmp)/"session"
            result=execute(ROOT/"examples/synthetic.json",dest,["fundamentals"])
            self.assertEqual(result["execution_level"],"skills_guided_only")
            self.assertEqual(json.loads((dest/"session.json").read_text()),result)
            run.assert_not_called()
            self.assertEqual(result["execution_states"],["requested","inputs_validated","blocked"])
    def test_unsupported_commands_rejected(self):
        with self.assertRaises(ValueError):execute("missing","unused",["report"])
    def test_session_cli(self):
        if doctor()["profile"] not in ("full","dev"):self.skipTest("Full runtime required")
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"session"
            proc=subprocess.run([sys.executable,str(ROOT/"scripts/research_session.py"),"--input",str(ROOT/"examples/synthetic.json"),"--out",str(out),"--command","fundamentals"],capture_output=True,text=True,timeout=300)
            self.assertEqual(proc.returncode,0,proc.stdout+proc.stderr)
            self.assertEqual(json.loads((out/"session.json").read_text())["execution_level"],"engine_executed")
            self.assertTrue((out/"fundamentals/artifacts/result.json").is_file())
            self.assertEqual(verify_session(ROOT/"examples/synthetic.json",out,["fundamentals"])["status"],"hashes_match")
            with self.assertRaises(ValueError):verify_session(ROOT/"examples/synthetic.json",out,["technical"])
            from execution_claims import verify_claims
            claim={"command":"fundamentals","pointer":"/data/0/fcf","value":130}
            self.assertEqual(verify_claims(ROOT/"examples/synthetic.json",out,["fundamentals"],[claim])["status"],"verified_local_claims")
            with self.assertRaises(ValueError):verify_claims(ROOT/"examples/synthetic.json",out,["fundamentals"],[dict(claim,value=131)])
            target=out/"fundamentals/artifacts/result.json"
            target.write_text("{}")
            with self.assertRaises(ValueError):verify_session(ROOT/"examples/synthetic.json",out,["fundamentals"])
