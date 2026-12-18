import sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from setup_provisioning import provision
from test_setup_runtime_e2e import observed

READY={"status":"ready","selection":"managed_provisioned","attempts":[{"qualification":{"status":"ready","exit_code":0,"fundamentals":"pass","exports":"pass"}}]}
class ProvisionTests(unittest.TestCase):
    def test_approval_and_fresh_recheck(self):
        calls=[]
        def run(paths,**kw):
            calls.append(kw["approved"])
            return None,[],{"status":"blocked","recovery":"approval_required"} if len(calls)==1 else READY
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve()/"runtime"
            self.assertEqual(provision(observed(),runtime_root=root,discover=lambda x:[],execute=run)["status"],"blocked")
            self.assertEqual(calls,[False])
            calls.clear()
            result=provision(observed(),approved=True,runtime_root=root,discover=lambda x:[],execute=run)
            self.assertEqual(calls,[False,True,False])
            self.assertEqual(result["status"],"ready")
    def test_no_local_executor(self):
        self.assertEqual(provision(observed(False),approved=True)["action"],"verify_local_executor")
