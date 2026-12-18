import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from setup_repair import repair
class RepairTests(unittest.TestCase):
    def test_always_rechecks_and_never_deletes(self):
        for status,recovery,action in (("ready",None,"continue_existing_research_gates"),
                                      ("limited","approval_required","offer_explicit_provisioning"),
                                      ("limited","inspect_or_choose_fresh_state","preserve_failed_environment_choose_fresh_root"),
                                      ("blocked",None,"verify_installation_or_supported_executor")):
            calls=[]
            def select(obs,**kwargs):
                calls.append(kwargs)
                return {"status":status,"previous_state":"ready","bootstrap":{"recovery":recovery}}
            result=repair({},state_root="test",exports=True,select=select)
            self.assertEqual(result["action"],action)
            self.assertTrue(calls[0]["exports"])
            self.assertFalse(result["automatic_delete"])
            self.assertFalse(result["automatic_install"])
