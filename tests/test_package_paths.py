import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from validate_package_paths import ROOT,check,check_members

class PackagePathTests(unittest.TestCase):
    def test_checkout(self):
        check()
    def test_missing(self):
        files={"skills/x/SKILL.md":b"Read ../../references/missing.md"}
        with self.assertRaises(ValueError):
            check_members(files)
        files["references/missing.md"]=b"fixture"
        check_members(files)
    def test_evaluate_from_arbitrary_working_directory(self):
        with tempfile.TemporaryDirectory(prefix="outside package ") as tmp:
            result=subprocess.run([sys.executable,str(ROOT/"scripts/evaluate.py"),"list"],cwd=tmp,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn("smoke-marker",result.stdout)
