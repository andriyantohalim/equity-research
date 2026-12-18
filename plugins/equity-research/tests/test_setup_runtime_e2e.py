import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"scripts"))
from host_fingerprint import template
from setup_runtime import select_mode

def observed(python=True):
    record = template("codex")
    keys = ["package_discovery", "skill_loading", "policy_loading", "python_execution" if python else "remote_mcp"]
    for key in keys:
        record["capabilities"][key] = {"status":"available", "evidence_sha256":"a"*64}
    return record

class SetupRuntimeTests(unittest.TestCase):
    def test_no_remote_service_claim(self):
        result = select_mode(observed(False))
        self.assertEqual(result["mode"], "factual_only")
        self.assertEqual(result["remote"], "not_implemented")
    def test_approval_and_reuse(self):
        calls = []
        def bootstrap(paths, **kwargs):
            calls.append(kwargs)
            receipt = {"status":"blocked","recovery":"approval_required"} if len(calls)==1 else {
                "status":"ready", "attempts":[{"qualification":{"status":"ready","exit_code":0,"fundamentals":"pass","exports":"pass"}}]}
            return None, [], receipt
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()/"state"
            one = select_mode(observed(), state_root=root, bootstrap_call=bootstrap)
            self.assertEqual(one["setup_state"], "awaiting_approval")
            two = select_mode(observed(), state_root=root, exports=True, bootstrap_call=bootstrap)
            self.assertEqual(two["mode"],"local")
            self.assertEqual(two["previous_state"],"awaiting_approval")
            self.assertTrue(two["exports"])
            self.assertTrue(all(c["approved"] is False for c in calls))
    def test_actual_cli_unavailable_and_synthetic_challenge(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"obs.json"
            path.write_text(json.dumps(template("chatgpt")), encoding="utf-8")
            proc = subprocess.run([sys.executable,str(ROOT/"scripts/setup_runtime.py"),"--observations",str(path)],capture_output=True,text=True,timeout=60)
            self.assertEqual(proc.returncode,2)
            self.assertEqual(json.loads(proc.stdout)["status"],"blocked")
        # Run the actual bundled deterministic fixture; full environment is required in canonical CI.
        from runtime_profile import doctor
        profile = doctor()
        proc = subprocess.run([sys.executable,str(ROOT/"scripts/activation_challenge.py"),"--nonce","d"*32],capture_output=True,text=True,timeout=180)
        receipt = json.loads(proc.stdout)
        self.assertEqual(receipt["host_acceptance"],"not_established")
        if profile["profile"] in ("full","dev"):
            self.assertEqual(proc.returncode,0,proc.stdout)
            self.assertEqual(receipt["status"],"qualified")
            self.assertEqual(receipt["nonce"],"d"*32)
            self.assertEqual(len(receipt["synthetic_sha256"]),64)
        else:
            self.assertEqual(proc.returncode,2)
            self.assertEqual(receipt["status"],"blocked")
