import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"scripts"))
from host_fingerprint import template
from setup_diagnostics import diagnose

class SetupDiagnosticsTests(unittest.TestCase):
    def test_mention_is_not_activation(self):
        data = diagnose(template("chatgpt"), expected_version="0.0.0")
        self.assertIn("installed_version_mismatch", data["issues"])
        self.assertIn("skill_loading_not_observed", data["issues"])
        self.assertFalse(data["automatic_reinstall"])
    def test_observed_activation_candidate(self):
        record = template("codex")
        for key in ("package_discovery", "skill_loading", "policy_loading", "python_execution"):
            record["capabilities"][key] = {"status": "available", "evidence_sha256": "a"*64}
        self.assertEqual(diagnose(record)["next_action"], "run_activation_challenge")
    def test_cli_blocked_without_host_observation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"observations.json"
            path.write_text(json.dumps(template("chatgpt")), encoding="utf-8")
            proc = subprocess.run([sys.executable, str(ROOT/"scripts/setup_diagnostics.py"), "--observations", str(path)], capture_output=True, text=True, timeout=60)
            self.assertEqual(proc.returncode, 2)
            self.assertEqual(json.loads(proc.stdout)["status"], "blocked")
