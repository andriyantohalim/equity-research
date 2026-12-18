import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from runtime_launcher import discover,select

class DiscoveryTests(unittest.TestCase):
    def test_absolute_path_and_venv_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            candidate=root/"python3.12"
            candidate.touch()
            candidate.chmod(0o700)
            env={"PATH":os.pathsep.join([".","",tmp,tmp]),"VIRTUAL_ENV":str(root/"venv")}
            found=discover(executable="/explicit/python",environ=env,platform="other")
            self.assertEqual(found,["/explicit/python",str(root/"venv/bin/python"),str(candidate)])

    def test_skips_incomplete_candidate(self):
        inspect=Mock(side_effect=[{"status":"limited"},{"status":"qualified_candidate","python":"3.12.1"}])
        selected,receipt=select(["/trusted/old","/trusted/new"],inspect=inspect)
        self.assertEqual(selected,"/trusted/new")
        self.assertEqual(len(receipt["attempts"]),2)
        self.assertNotIn("/trusted",json.dumps(receipt))

    def test_explicit_candidate_cli(self):
        proc=subprocess.run([sys.executable,str(ROOT/"scripts/runtime_launcher.py"),"--candidate",sys.executable,"--show-selected"],capture_output=True,text=True,timeout=90)
        result=json.loads(proc.stdout)
        self.assertIn(proc.returncode,(0,2))
        if proc.returncode==0:
            self.assertEqual(result["selected_python"],sys.executable)
        else:
            self.assertNotIn("selected_python",result)
