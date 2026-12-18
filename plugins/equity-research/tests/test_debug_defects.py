import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from debug_defects import classify
from debug_trace import normalize,summarize
from debug_config import configure
class DefectTests(unittest.TestCase):
    def test_missing_trace_not_proven_model_fault(self):
        c=configure("both","copilot","report",fmt="pdf")
        rows=classify(c,[{"check":"report_binding","status":"not_run","evidence":"unavailable"}],summarize([]),["numeric_mismatch"])
        self.assertEqual({r["code"] for r in rows},{"binding_unavailable","host_trace_unavailable","numeric_mismatch"})
        self.assertTrue(all(r["cause_status"]=="unconfirmed" for r in rows))
    def test_host_failure_remains_declared(self):
        c=configure("debug","copilot","host_only")
        events=normalize([dict(stage="acquisition",kind="tool",name="public_web",outcome="blocked",duration_ms=None)])
        rows=classify(c,[],summarize(events),[])
        self.assertEqual(rows[0]["evidence"],"caller_recorded")
        self.assertEqual(rows[0]["stage"],"acquisition")
