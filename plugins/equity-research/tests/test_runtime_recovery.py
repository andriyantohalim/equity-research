import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from runtime_recovery import assess

class RecoveryTests(unittest.TestCase):
    def test_missing_corrupt_and_changed_environments_are_not_deleted(self):
        with tempfile.TemporaryDirectory() as temp:
            state=Path(temp)/"state"
            identify=lambda root:("test",root/"lock")
            verify=Mock(return_value={"numpy":"1"})
            self.assertEqual(assess(state,identify=identify,verify=verify)["status"],"setup_required")
            self.assertFalse(state.exists())
            folder=state/"environments/test"
            folder.mkdir(parents=True)
            self.assertEqual(assess(state,identify=identify,verify=verify)["status"],"incomplete_environment")
            marker=folder/"qualified.json"
            marker.write_text("invalid")
            self.assertEqual(assess(state,identify=identify,verify=verify)["status"],"changed_environment")
            self.assertEqual(marker.read_text(),"invalid")
            python=folder/"venv"/("Scripts/python.exe" if sys.platform=="win32" else "bin/python")
            python.parent.mkdir(parents=True)
            python.touch()
            marker.write_text(json.dumps({"identity":"test","dependencies":{"numpy":"1"}}))
            self.assertEqual(assess(state,identify=identify,verify=verify)["status"],"reusable_candidate")
            verify.return_value={"numpy":"2"}
            self.assertEqual(assess(state,identify=identify,verify=verify)["status"],"changed_environment")
            self.assertTrue(python.exists())

    def test_missing_resources_and_unsafe_root(self):
        verify=Mock()
        self.assertEqual(assess(ROOT,verify=verify)["status"],"unsafe_state_root")
        with tempfile.TemporaryDirectory() as tmp:
            def fail(root):raise ValueError("missing")
            self.assertEqual(assess(Path(tmp)/"state",identify=fail,verify=verify)["status"],"runtime_or_package_unavailable")
        verify.assert_not_called()

    def test_recovery_cli_is_read_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            state=Path(tmp)/"state"
            run=subprocess.run([sys.executable,str(ROOT/"scripts/runtime_recovery.py"),"--state-root",str(state)],capture_output=True,text=True,timeout=30)
            self.assertEqual(run.returncode,2)
            self.assertFalse(json.loads(run.stdout)["automatic_install"])
            self.assertFalse(state.exists())
