import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from recovery_guidance import recovery

class RecoveryGuidanceTests(unittest.TestCase):
    def test_stop_precedes_retry_and_deduplicates(self):
        r=recovery(["render_failed","policy_unavailable","render_failed"])
        self.assertEqual(r["mode"],"stop")
        self.assertEqual(len(r["blockers"]),2)
        self.assertEqual(r["rating"],"NO_RATING")
    def test_denied_does_not_retry(self):
        self.assertEqual(recovery(["access_denied"])["mode"],"narrow_scope")
    def test_unknown_and_untrusted_input(self):
        self.assertEqual(recovery(["unknown"])["mode"],"stop")
        for v in ([],["arbitrary exception with secret"],"access_denied"):
            with self.assertRaises(ValueError):recovery(v)
