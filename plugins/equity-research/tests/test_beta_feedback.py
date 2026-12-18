import copy,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from beta_feedback import template,summarize

class BetaFeedbackTests(unittest.TestCase):
    def setUp(self):
        self.d=template("a"*40,"b"*64)
        self.issue=dict(id="BETA-1",host="codex",area="data_quality",severity="critical",
                        state="open",issue_number=None,retest_sha256=None)
    def test_empty_never_passes(self):
        r=summarize(self.d)
        self.assertEqual(r["status"],"review_required")
        self.assertEqual(r["external_beta"],"not_established")
    def test_blocker_and_retest(self):
        self.d["issues"]=[self.issue]
        self.assertEqual(summarize(self.d)["status"],"blocked")
        self.issue["state"]="resolved"
        with self.assertRaises(ValueError):summarize(self.d)
        self.issue["retest_sha256"]="c"*64
        self.assertEqual(summarize(self.d)["resolved"],1)
        self.assertEqual(summarize(self.d)["status"],"review_required")
    def test_duplicate_and_unstructured_fields(self):
        self.d["issues"]=[self.issue,copy.deepcopy(self.issue)]
        with self.assertRaises(ValueError):summarize(self.d)
        self.d["issues"]=[dict(self.issue,raw_prompt="private data")]
        with self.assertRaises(ValueError):summarize(self.d)
        with self.assertRaises(ValueError):template("main","b"*64)
