import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from repeated_evaluation import compare,execute
from evaluate import suite,prepare
class RepeatedEvaluationTests(unittest.TestCase):
    def test_blocked_runs_and_identity(self):
        s=suite();runs=[prepare(s,"codex","model","fixture") for _ in range(3)]
        self.assertEqual(compare(s,runs)["pass_k"],0)
        with self.assertRaises(ValueError):compare(s,[runs[0]]*3)
        runs[1]["model"]="different"
        with self.assertRaises(ValueError):compare(s,runs)
    def test_real_local_process_not_host(self):
        a=execute({"id":"test"},[sys.executable,"-c","import json,sys; print(json.dumps({'id':json.load(sys.stdin)['case']['id']}))"])
        self.assertEqual(a["status"],"awaiting_independent_review")
        self.assertEqual(a["output"]["id"],"test")
        self.assertEqual(execute({},[sys.executable,"-c","raise SystemExit(3)"])["status"],"adapter_failed")
