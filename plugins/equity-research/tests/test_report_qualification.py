import sys,unittest,tempfile,json,subprocess
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from report_qualification import qualify_reports
from runtime_profile import doctor
class ReportQualificationTests(unittest.TestCase):
    def test_blocked_receipt_cannot_qualify(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch("report_qualification.run_research",return_value={"status":"blocked"}),patch("report_qualification.verify_directory") as verify:
                result=qualify_reports(tmp)
                self.assertEqual(result["status"],"blocked")
                verify.assert_not_called()
    def test_five_formats_e2e(self):
        if doctor()["profile"] not in ("full","dev"):
            self.skipTest("Full reporting dependencies required")
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"out"
            proc=subprocess.run([sys.executable,str(ROOT/"scripts/report_qualification.py"),"--out",str(out)],capture_output=True,text=True,timeout=900)
            self.assertEqual(proc.returncode,0,proc.stdout+proc.stderr)
            result=json.loads((out/"report-qualification.json").read_text())
            self.assertEqual(result["status"],"structural_pass")
            self.assertEqual(set(result["formats"]),{"docx","xlsx","pptx","pdf","html"})
            self.assertEqual(result["visual_review"],"not_run")
            self.assertEqual(result["rating"],"NO_RATING")
            self.assertTrue((out/"execution-receipt.json").is_file())
