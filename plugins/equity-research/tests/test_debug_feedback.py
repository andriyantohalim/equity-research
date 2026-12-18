import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from debug_feedback import drafts
from test_debug_archive import sample
class FeedbackTests(unittest.TestCase):
    def test_draft_is_sanitized_stable_and_never_sent(self):
        record=sample()
        result=drafts(record)
        self.assertEqual(result,drafts(record))
        self.assertTrue(result["approval_required"])
        self.assertEqual(result["submission"],"not_sent")
        self.assertTrue(result["issues"])
        self.assertNotIn("private prompt",str(result))
        self.assertNotIn("/private/home",str(result))
        self.assertEqual(result["issues"][0]["regression"]["status"],"proposed_not_executed")
