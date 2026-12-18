import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from mcp_application import Application
class ApplicationTests(unittest.TestCase):
    def test_status_is_not_qualification(self):
        class Backend:
            def status(self):return {"identity":{"plugin_version":"test"},"profile":"skills_only","supported_python":True}
        result=Application(Backend()).runtime_status()
        self.assertEqual(result["status"],"candidate")
        self.assertEqual(result["host_acceptance"],"not_established")
        self.assertTrue(result["capabilities"]["qualification_required"])

    def test_actual_backend_qualification_dispatch(self):
        class Backend:
            def qualify(self,*,exports):
                return {"status":"blocked","identity":{},"runtime":{"export_qualified":False},"synthetic_sha256":None}
        result=Application(Backend()).qualify_runtime(True)
        self.assertEqual(result["status"],"blocked")
        self.assertIsNone(result["synthetic_sha256"])
