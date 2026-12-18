import sys,unittest
from pathlib import Path
from unittest.mock import Mock
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from runtime_bootstrap import bootstrap
class ReuseTests(unittest.TestCase):
    def test_managed_reuse_requalified(self):
        probe=Mock(return_value={"status":"supported","profile":"skills_only"})
        managed=Mock(return_value=("managed-python",{"status":"reused"}))
        qualify=Mock(return_value={"status":"ready"})
        selected,_,receipt=bootstrap(["base"],state_root="state",probe=probe,managed=managed,qualify=qualify)
        self.assertEqual(selected,"managed-python")
        self.assertEqual(receipt["selection"],"managed_reuse")
        managed.assert_called_once_with("base","state")
        qualify.assert_called_once_with("managed-python",False)
    def test_corrupt_managed_runtime_does_not_pass(self):
        selected,_,receipt=bootstrap(["base"],state_root="state",probe=Mock(return_value={"status":"supported","profile":"skills_only"}),managed=Mock(return_value=("managed",{"status":"reused"})),qualify=Mock(return_value={"status":"blocked"}))
        self.assertIsNone(selected);self.assertEqual(receipt["status"],"blocked")

    def test_stable_platform_state_root(self):
        from runtime_bootstrap import default_state_root
        home=Path.home()
        for platform in ("darwin","win32","linux"):
            path=default_state_root(platform=platform,home=home)
            self.assertIn(home,path.parents)
            self.assertEqual(path,default_state_root(platform=platform,home=home))
            self.assertEqual(path.name,"runtime")
