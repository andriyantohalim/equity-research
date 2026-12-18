import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import execution_receipt as e

class ExecutionReceiptTests(unittest.TestCase):
    def test_unqualified_does_not_execute(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"out"
            execute=Mock()
            result=e.run_research("fundamentals",ROOT/"examples/synthetic.json",out,probe=lambda **_:{"profile":"skills_only"},execute=execute)
            self.assertEqual(result["status"],"blocked")
            self.assertIsNone(result["exit_code"])
            self.assertEqual(json.loads((out/"execution-receipt.json").read_text()),result)
            execute.assert_not_called()

    def test_real_engine_and_tamper_detection(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"out"
            fixture=ROOT/"examples/synthetic.json"
            result=e.run_research("fundamentals",fixture,out,probe=lambda **_:{"profile":"full","core_qualified":True})
            self.assertEqual(result["status"],"completed")
            self.assertEqual(result["exit_code"],0)
            self.assertEqual(result["schema_version"],2)
            self.assertEqual(result["package_sha256"],e.execution_identity()["package_sha256"])
            self.assertEqual(result["policy_sha256"],e.execution_identity()["policy_sha256"])
            self.assertEqual(e.verify(out,fixture)["status"],"hashes_match")
            self.assertNotIn(str(ROOT),json.dumps(result))
            receipt=out/"execution-receipt.json"
            receipt.write_text(json.dumps(dict(result,policy_sha256="0"*64)))
            with self.assertRaises(ValueError):e.verify(out,fixture)
            receipt.write_text(json.dumps(result))
            self.assertEqual(result["artifacts"][0]["path"],"result.json")
            (out/"artifacts/result.json").write_text("{}")
            with self.assertRaises(ValueError):e.verify(out,fixture)
            with self.assertRaises(FileExistsError):e.run_research("fundamentals",fixture,out)

    def test_cli_e2e_with_actual_qualification(self):
        from runtime_profile import doctor
        if doctor()["profile"] not in ("full","dev"):
            self.skipTest("Full runtime required for qualification E2E")
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"out"
            fixture=ROOT/"examples/synthetic.json"
            result=subprocess.run([sys.executable,str(ROOT/"scripts/execution_receipt.py"),"run","fundamentals","--input",str(fixture),"--out",str(out)],capture_output=True,text=True,timeout=300)
            self.assertEqual(result.returncode,0,result.stdout)
            self.assertEqual(e.verify(out,fixture)["status"],"hashes_match")
