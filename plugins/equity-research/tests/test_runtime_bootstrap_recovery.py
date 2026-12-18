import sys,unittest
from pathlib import Path
from unittest.mock import Mock
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from runtime_bootstrap import bootstrap
class RecoveryTests(unittest.TestCase):
    def test_approval_required_then_provision_and_qualify(self):
        probe=Mock(return_value={"status":"supported","profile":"skills_only"})
        managed=Mock(return_value=(None,{"status":"blocked"}))
        qualify=Mock(return_value={"status":"ready"})
        selected,_,r=bootstrap(["base"],state_root="state",probe=probe,managed=managed,qualify=qualify)
        self.assertIsNone(selected);self.assertEqual(r["recovery"],"approval_required")
        managed.assert_called_once_with("base","state")
        qualify.assert_not_called()
        managed.reset_mock()
        managed.side_effect=[(None,{"status":"blocked"}),("venv",{"status":"created"})]
        selected,_,r=bootstrap(["base"],state_root="state",approved=True,probe=probe,managed=managed,qualify=qualify)
        self.assertEqual(selected,"venv");self.assertEqual(r["recovery"],"completed")
        managed.assert_called_with("base","state",install=True)
        qualify.assert_called_once_with("venv",False)
    def test_no_supported_interpreter_no_install(self):
        managed=Mock()
        _,_,r=bootstrap(["old"],state_root="state",approved=True,probe=Mock(return_value={"status":"unsupported"}),managed=managed)
        self.assertEqual(r["recovery"],"supported_interpreter_required")
        managed.assert_not_called()
    def test_failed_provision_preserved(self):
        managed=Mock(return_value=(None,{"status":"blocked"}))
        _,_,r=bootstrap(["one","two"],state_root="state",approved=True,probe=Mock(return_value={"status":"supported","profile":"skills_only"}),managed=managed)
        self.assertEqual(r["recovery"],"inspect_or_choose_fresh_state")
        self.assertFalse(r["automatic_delete"])
        self.assertEqual(sum(c.kwargs.get("install",False) for c in managed.call_args_list),1)
