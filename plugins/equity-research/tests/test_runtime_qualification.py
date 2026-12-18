import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from runtime_qualification import qualify

class QualificationTests(unittest.TestCase):
    def test_unsupported_and_blocked_package_never_execute(self):
        for supported,status in [(False,"limited"),(True,"blocked")]:
            execute=Mock()
            result=qualify(probe=lambda:{"profile":"skills_only","supported_python":supported,"package_available":True},diagnostics=lambda:{"status":status},execute=execute)
            self.assertFalse(result["core_qualified"])
            execute.assert_not_called()

    def test_engine_failure(self):
        result=qualify(probe=lambda:{"profile":"full","supported_python":True,"package_available":True},diagnostics=lambda:{"status":"local_checks_pass"},execute=Mock(return_value=Mock(returncode=2)))
        self.assertEqual(result["execution"]["fundamentals"],"fail")
        self.assertFalse(result["core_qualified"])

    def test_actual_offline_qualification(self):
        run=subprocess.run([sys.executable,str(ROOT/"scripts/runtime_qualification.py")],capture_output=True,text=True,timeout=300)
        result=json.loads(run.stdout)
        self.assertIn(run.returncode,(0,2))
        self.assertEqual(result["core_qualified"],run.returncode==0)
        if result["profile"] in ("full","dev"):
            self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(result["execution"]["fundamentals"],"pass")
        self.assertFalse(result["export_qualified"])
        self.assertEqual(result["host_acceptance"],"not_established")

    def test_five_format_export_qualification_e2e(self):
        from runtime_profile import doctor
        if doctor()["profile"] not in ("full","dev"):
            self.skipTest("Full reporting runtime required")
        run=subprocess.run([sys.executable,str(ROOT/"scripts/runtime_qualification.py"),"--exports"],capture_output=True,text=True,timeout=600)
        self.assertEqual(run.returncode,0,run.stdout)
        result=json.loads(run.stdout)
        self.assertTrue(result["export_qualified"])
        self.assertEqual(result["execution"]["exports"],"pass")
        self.assertEqual(result["host_acceptance"],"not_established")
