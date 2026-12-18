import sys,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from rollback_plan import plan
class RollbackTests(unittest.TestCase):
    def test_no_prior_means_disable(self):
        current={"revision":"a"*40,"archive_sha256":"b"*64,"version":"0.99.0"}
        with patch("rollback_plan.binding",return_value=current):
            r=plan({},"unused")
        self.assertEqual(r["strategy"],"disable_without_downgrade")
        self.assertEqual(r["status"],"rehearsal_required")
        self.assertIsNone(r["fallback"])
    def test_approved_prior_binding_required(self):
        current={"revision":"a"*40,"archive_sha256":"b"*64,"version":"0.99.0"}
        prior={"revision":"c"*40,"archive_sha256":"d"*64,"version":"0.90.0"}
        approval={**prior,"status":"owner_approved_distribution","decision_sha256":"e"*64,"owner":"Fixture owner"}
        with patch("rollback_plan.binding",side_effect=[current,prior]):
            self.assertEqual(plan({},"new",({},"old",approval))["strategy"],"disable_and_restore_reviewed_package")
        with patch("rollback_plan.binding",side_effect=[current,prior]):
            with self.assertRaises(ValueError):plan({},"new",({},"old",{**approval,"archive_sha256":"0"*64}))
        with patch("rollback_plan.binding",side_effect=[current,current]):
            with self.assertRaises(ValueError):plan({},"new",({},"old",approval))
