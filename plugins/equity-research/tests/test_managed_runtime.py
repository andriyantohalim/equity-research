import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock,patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import managed_runtime as m

class ManagedRuntimeTests(unittest.TestCase):
    def test_explicit_install_and_reuse(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(m,"identity",return_value=("test",ROOT/"lock")):
            state=Path(tmp)/"state"
            installer=Mock()
            verify=Mock(return_value={"numpy":"test"})
            with self.assertRaises(ValueError):m.provision(state,installer=installer,verify=verify)
            self.assertFalse(state.exists())
            python,status=m.provision(state,True,installer=installer,verify=verify)
            self.assertEqual(status,"created")
            self.assertEqual(m.provision(state,installer=installer,verify=verify),(python,"reused"))
            installer.assert_called_once()
            verify.return_value={"numpy":"changed"}
            with self.assertRaises(ValueError):m.provision(state,installer=installer,verify=verify)

    def test_failure_not_qualified(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(m,"identity",return_value=("test",ROOT/"lock")):
            state=Path(tmp)/"state"
            installer=Mock(side_effect=OSError("failed"))
            with self.assertRaises(OSError):m.provision(state,True,installer=installer)
            with self.assertRaises(ValueError):m.provision(state,True,installer=installer)
            self.assertFalse((state/"environments/test/qualified.json").exists())

    def test_package_state_disallowed(self):
        with self.assertRaises(ValueError):m.provision(ROOT/"runtime")

    def test_unapproved_cli_does_not_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            state=Path(tmp)/"runtime"
            result=subprocess.run([sys.executable,str(ROOT/"scripts/managed_runtime.py"),"--state-root",str(state)],capture_output=True,text=True,timeout=30)
            self.assertEqual(result.returncode,2)
            self.assertEqual(json.loads(result.stdout)["status"],"blocked")
            self.assertFalse(state.exists())

    def test_real_package_identity_is_versioned(self):
        if tuple(sys.version_info[:2]) not in ((3,11),(3,12)):
            self.skipTest("Supported interpreter required")
        key,lock=m.identity()
        self.assertTrue(key.startswith(json.loads((ROOT/"plugin.json").read_text())["version"]+"-py"))
        self.assertTrue(lock.is_file())
        self.assertEqual(m.identity()[0],key)

    def test_dependency_verification_rejects_unpinned(self):
        with tempfile.TemporaryDirectory() as tmp:
            lock=Path(tmp)/"lock.txt"
            lock.write_text("numpy==1.0\n")
            runner=Mock(return_value=Mock(stdout='{"numpy":"2.0"}'))
            with self.assertRaises(ValueError):
                m.verify_environment(sys.executable,lock,run=runner)
            runner.assert_called_once()
