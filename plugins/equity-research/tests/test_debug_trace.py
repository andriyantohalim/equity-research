import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from debug_trace import normalize,summarize
class TraceTests(unittest.TestCase):
    def test_missing_and_conflicting_events(self):
        row=dict(stage="runtime",kind="tool",name="research_preflight",outcome="pass",duration_ms=12)
        rows=normalize([row,dict(row,outcome="fail")])
        self.assertEqual(rows[0]["evidence"],"caller_recorded")
        self.assertEqual(summarize(rows)["runtime"]["status"],"fail")
        self.assertEqual(summarize(rows)["analysis"]["status"],"unknown")
    def test_free_text_and_unknown_tools_rejected(self):
        row=dict(stage="analysis",kind="tool",name="fundamentals",outcome="pass",duration_ms=None)
        for bad in (dict(row,name="secret"),dict(row,raw="private"),dict(row,duration_ms=True),dict(row,outcome="unknown",duration_ms=1)):
            with self.assertRaises(ValueError):normalize([bad])
