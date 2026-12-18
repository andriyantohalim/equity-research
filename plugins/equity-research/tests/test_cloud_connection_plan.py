import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from cloud_connection_plan import plan
class CloudPlanTests(unittest.TestCase):
    def test_no_false_registration(self):
        row=plan("https://mcp.example.com/mcp")
        self.assertEqual(row["status"],"blocked")
        self.assertFalse(row["registration_performed"])
        for url in ("http://mcp.example.com/mcp","https://user:pw@example.com/mcp","https://127.0.0.1/mcp","https://example.com/mcp?token=secret","https://host.local/mcp"):
            with self.assertRaises(ValueError):plan(url)
