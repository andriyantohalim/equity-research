import json,sys,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from runtime_bootstrap import dispatch
class DispatchTests(unittest.TestCase):
    def test_only_fixed_entrypoints(self):
        with self.assertRaises(ValueError):dispatch("python","shell",source="a",destination="b")
        with self.assertRaises(ValueError):dispatch("python","report",source="a",destination="b")
    def test_receipt_required_not_just_exit_zero(self):
        for result,code,status in (({"status":"completed"},0,"blocked"),({"status":"completed","execution_level":"engine_executed"},0,"completed"),({"status":"completed","execution_level":"engine_executed"},2,"blocked")):
            with patch("runtime_bootstrap.invoke",return_value=SimpleNamespace(stdout=json.dumps(result),returncode=code)) as run:
                observed=dispatch("/trusted/python","session",source="a",destination="b",commands=["fundamentals"])
                self.assertEqual(observed["status"],status)
                self.assertEqual(run.call_args.args[1],"research_session.py")

    def test_advanced_session_requires_report_scope(self):
        with patch("runtime_bootstrap.invoke") as run:
            for cmd in ("valuation","advanced-analysis"):
                with self.assertRaises(ValueError):dispatch("/trusted/python","session",source="a",destination="b",commands=[cmd])
            run.assert_not_called()
    def test_created_report_automatically_reopened(self):
        created=SimpleNamespace(stdout=json.dumps({"status":"completed","execution_level":"engine_executed","delivery_state":"engine_artifact_created"}),returncode=0)
        verified=SimpleNamespace(stdout=json.dumps({"status":"hashes_match","execution_level":"engine_executed","delivery_state":"verified_engine_artifact"}),returncode=0)
        for check,status in ((verified,"completed"),(SimpleNamespace(stdout='{"status":"blocked"}',returncode=2),"blocked")):
            with patch("runtime_bootstrap.invoke",side_effect=[created,check]) as run:
                result=dispatch("/trusted/python","report",source="a",destination="b",configuration="c")
                self.assertEqual(result["status"],status)
                self.assertEqual(run.call_count,2)
                self.assertIn("--verify",run.call_args.args[2])
                self.assertEqual(result["result"]["delivery_state"],"verified_engine_artifact" if status=="completed" else "withheld")
