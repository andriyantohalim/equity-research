import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from setup_readiness import readiness

class ReadinessTests(unittest.TestCase):
    def test_missing_activation(self):
        self.assertEqual(readiness({"status":"blocked"}, {"status":"ready"})["status"], "blocked")
    def test_only_observed_execution(self):
        diag = {"status":"activation_candidate"}
        self.assertFalse(readiness(diag, {"status":"ready"})["analytics"])
        receipt = {"status":"ready","attempts":[{"qualification":{"status":"ready","exit_code":0,"fundamentals":"pass","exports":"not_checked"}}]}
        self.assertTrue(readiness(diag, receipt)["analytics"])
        self.assertFalse(readiness(diag, receipt, exports=True)["exports"])
        receipt["attempts"][0]["qualification"]["exports"]="pass"
        self.assertTrue(readiness(diag, receipt, exports=True)["exports"])
    def test_approval_and_factual_scope(self):
        diag = {"status":"activation_candidate"}
        self.assertEqual(readiness(diag, {"recovery":"approval_required"})["next_action"],"request_install_approval")
        self.assertEqual(readiness(diag, analytical=False)["next_action"],"bounded_factual_lookup")
