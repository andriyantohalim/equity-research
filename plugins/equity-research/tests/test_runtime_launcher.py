import json,sys,unittest,subprocess
from pathlib import Path
from unittest.mock import Mock
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from runtime_launcher import probe,select

class RuntimeLauncherTests(unittest.TestCase):
    def test_never_select_unsupported(self):
        result=Mock(returncode=0,stdout=json.dumps(dict(python="3.9.6",supported_python=True,package_available=True,profile="full")))
        self.assertEqual(probe(sys.executable,run=Mock(return_value=result))["status"],"limited")
    def test_selection_and_redaction(self):
        inspect=Mock(side_effect=[{"status":"limited"},{"status":"qualified_candidate","python":"3.12.1"}])
        selected,receipt=select(["/private/a","/private/b"],inspect=inspect)
        self.assertEqual(selected,"/private/b")
        self.assertNotIn("/private",json.dumps(receipt))
        self.assertEqual(select([],inspect=inspect)[1]["status"],"skills_only")
    def test_actual_runtime_cli(self):
        result=subprocess.run([sys.executable,str(ROOT/"scripts/runtime_launcher.py")],capture_output=True,text=True,timeout=60)
        self.assertIn(result.returncode,(0,2))
        receipt=json.loads(result.stdout)
        self.assertEqual(receipt["status"],"qualified_candidate" if result.returncode==0 else "skills_only")
        self.assertEqual(receipt["host_acceptance"],"not_established")
