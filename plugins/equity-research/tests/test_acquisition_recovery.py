import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from acquisition_fallback import recovery_plan
from test_data_provider import provider

class RecoveryTests(unittest.TestCase):
    def test_denied_never_replayed(self):
        inv=[provider("denied"),provider("public","secondary"),provider("private",authorized=False)]
        observed=[{"provider":"denied","outcome":"access_denied"}]
        r=recovery_plan("prices",inv,observed)
        self.assertEqual(r["candidate_ids"],["public"])
        self.assertEqual(r["attempts"],observed)
        self.assertFalse(r["executed"])
        self.assertEqual(recovery_plan("prices",inv,observed,allowed_ids=["denied"])["candidate_ids"],[])
    def test_conflict_and_stale_are_distinct(self):
        inv=[provider("a")]
        def action(outcome):
            return recovery_plan("prices",inv,[{"provider":"a","outcome":outcome}])["next_action"]
        self.assertEqual(action("conflicting"),"reconcile_conflicting_evidence")
        self.assertEqual(action("stale"),"request_newer_observation")
        self.assertEqual(action("success"),"validate_observed_data")
    def test_malformed_attempt_fails(self):
        with self.assertRaises(ValueError):
            recovery_plan("prices",[],[{"provider":"x","outcome":"fiction"}])
