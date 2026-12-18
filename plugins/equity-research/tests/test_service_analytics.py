import sys,unittest
from pathlib import Path
from unittest.mock import Mock
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from service_analytics import run
from service_sessions import Sessions
from service_contracts import AnalysisRequest
class AnalyticsTests(unittest.TestCase):
    def test_unvalidated_or_advanced_never_dispatch(self):
        store=Sessions();self.addCleanup(store.close);key=store.create();backend=Mock()
        for command in ("fundamentals","advanced-analysis"):
            with self.assertRaises(ValueError):run(backend,store.get(key),AnalysisRequest(key,(command,)))
        backend.analyze.assert_not_called()
