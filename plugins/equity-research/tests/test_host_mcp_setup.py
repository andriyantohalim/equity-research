import json,sys,tomllib,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from host_mcp_setup import local
class HostSetupTests(unittest.TestCase):
    def test_toml_candidate_and_no_auto_install(self):
        row=local(ROOT,sys.executable)
        cfg=tomllib.loads(row["configuration"])["mcp_servers"]["equity-research"]
        self.assertEqual(cfg["command"],sys.executable)
        self.assertEqual(Path(cfg["args"][0]),ROOT.resolve()/"scripts/equity_mcp_server.py")
        self.assertFalse(row["automatic_install"])
    def test_relative_interpreter_rejected(self):
        with self.assertRaises(ValueError):local(ROOT,"python")

    def test_copilot_config(self):
        row=local(ROOT,sys.executable,"copilot")
        cfg=json.loads(row["configuration"])["mcpServers"]["equity-research"]
        self.assertEqual(cfg["type"],"local")
        self.assertEqual(cfg["tools"],["*"])
        self.assertEqual(Path(cfg["args"][0]),ROOT.resolve()/"scripts/equity_mcp_server.py")
        self.assertEqual(row["host_acceptance"],"not_established")
