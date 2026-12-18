import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from service_backend import select_backend,capabilities
from research_service import ResearchService
class BackendTests(unittest.TestCase):
    def test_local_only(self):
        self.assertIsInstance(select_backend(),ResearchService)
        for mode in ("remote","https://example.com","auto"):
            with self.assertRaises(ValueError):select_backend(mode)
        self.assertEqual(capabilities()["remote"],"not_configured")
        self.assertTrue(capabilities()["qualification_required"])
