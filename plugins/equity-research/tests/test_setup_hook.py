import subprocess,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from setup_hook import hint
class HookTests(unittest.TestCase):
    def test_opt_in_and_selection(self):
        self.assertEqual(hint(enabled=True)["status"],"silent")
        self.assertEqual(hint(plugin_selected=True)["status"],"silent")
        self.assertEqual(hint(enabled=True,plugin_selected=True)["action"],"offer_setup")
    def test_cli_silent(self):
        result=subprocess.run([sys.executable,str(ROOT/"scripts/setup_hook.py"),"--enabled"],capture_output=True,text=True,timeout=30)
        self.assertEqual(result.returncode,0)
        self.assertEqual(result.stdout,"")
