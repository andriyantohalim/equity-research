import sys,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research_preflight import preflight
class PreflightTests(unittest.TestCase):
    def test_imports_are_not_execution(self):
        with patch("research_preflight.qualify",return_value={"core_qualified":True,"profile":"full"}):
            self.assertEqual(preflight()["status"],"blocked")
    def test_export_requires_probe(self):
        with patch("research_preflight.qualify",return_value={"core_qualified":True,"execution":{"fundamentals":"pass"},"export_qualified":False}):
            self.assertEqual(preflight()["status"],"ready")
            self.assertEqual(preflight(exports=True)["status"],"blocked")
    def test_real_preflight(self):
        from runtime_profile import doctor
        if doctor()["profile"] not in ("full","dev"):self.skipTest("Full runtime required")
        result=preflight()
        self.assertEqual(result["status"],"ready")
        self.assertNotIn("package_root",result["runtime"])
