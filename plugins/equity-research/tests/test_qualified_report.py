import json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from qualified_report import produce,verify_delivery
from capability_gate import configure
from scoped_report import scope_for
from research import read
from runtime_profile import doctor
class QualifiedReportTests(unittest.TestCase):
    def setUp(self):
        self.source=ROOT/"examples/synthetic.json"
        self.d=read(self.source)
        self.request=configure("standard_research",["fundamentals"],scope_for(self.d,"markdown"))
    def test_advanced_without_consent_stops_before_execution(self):
        request=configure("advanced_research",["balanced_thesis"],scope_for(self.d,"markdown"))
        with tempfile.TemporaryDirectory() as tmp,patch("qualified_report.execute") as run:
            out=Path(tmp)/"report"
            with self.assertRaises(ValueError):produce(self.source,out,request,fmt="markdown")
            run.assert_not_called()
            self.assertFalse(out.exists())
    def test_blocked_session_no_artifact(self):
        with tempfile.TemporaryDirectory() as tmp,patch("qualified_report.execute",return_value={"status":"blocked"}):
            out=Path(tmp)/"report"
            self.assertEqual(produce(self.source,out,self.request,fmt="markdown")["status"],"blocked")
            self.assertFalse((out/"research.md").exists())
    def test_actual_scoped_report_e2e(self):
        if doctor()["profile"] not in ("full","dev"):self.skipTest("Full runtime required")
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"report"
            result=produce(self.source,out,self.request,fmt="markdown")
            self.assertEqual(result["status"],"completed")
            self.assertIn("Engine-executed research",(out/"research.md").read_text())
            self.assertTrue((out/"session/fundamentals/execution-receipt.json").is_file())
            self.assertTrue((out/"report-receipt.json").is_file())
            self.assertNotIn("NO_RATING",(out/"research.md").read_text())
            self.assertEqual(verify_delivery(self.source,out,self.request,fmt="markdown")["delivery_state"],"verified_engine_artifact")
            from delivery_gate import report
            self.assertEqual(report(self.source,out,self.request,fmt="markdown")["delivery_state"],"verified_engine_artifact")
            path=out/"report-receipt.json"
            path.write_text(json.dumps(dict(result,execution_states=["requested","artifact_reopened"])))
            with self.assertRaises(ValueError):verify_delivery(self.source,out,self.request,fmt="markdown")
            self.assertEqual(report(self.source,out,self.request,fmt="markdown")["delivery_state"],"withheld")
