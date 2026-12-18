import json,sys,tempfile,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from capability_negotiation import negotiate
from host_adapter import HostAdapter
from host_capabilities import template
class NegotiationTests(unittest.TestCase):
    def capture(self,available,inventory=()):
        t=template("copilot")
        for key in available:t["capabilities"][key]={"status":"available","evidence":"test fixture"}
        return HostAdapter("copilot",lambda:t,lambda:{"discovery_status":"complete","inventory":list(inventory)}).capture()
    def test_modes(self):
        base=["skill_loading","policy_loading"]
        full={"profile":"full","core_qualified":True,"export_qualified":True}
        self.assertEqual(negotiate(self.capture([]),full,[])["mode"],"blocked")
        self.assertEqual(negotiate(self.capture(base),full,[])["mode"],"skills_only")
        self.assertEqual(negotiate(self.capture(base+["web_search"]),full,["prices"])["mode"],"limited_research")
        self.assertEqual(negotiate(self.capture(base+["python_execution"]),full,["prices"])["mode"],"local_analytical")
        row=dict(id="fixture",kind="structured",datasets=["prices"],authorized=True,read_only=True,instrument_only=True,contract_verified=True)
        capture=self.capture(base+["python_execution","authorized_data_provider","artifact_export"],[row])
        self.assertEqual(negotiate(capture,full,["prices"],exports=True)["mode"],"full_research_candidate")
        self.assertEqual(negotiate(capture,full,["financials"])["provider_gaps"],["financials"])
        capture["inventory_sha256"]="tampered"
        with self.assertRaises(ValueError):negotiate(capture,full,[])
    def test_cli_unknown_host_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            a=Path(tmp)/"obs.json";b=Path(tmp)/"inventory.json"
            a.write_text(json.dumps(template("chatgpt")))
            b.write_text(json.dumps({"discovery_status":"unsupported","inventory":[]}))
            p=subprocess.run([sys.executable,str(ROOT/"scripts/capability_negotiation.py"),"--observations",str(a),"--inventory",str(b)],capture_output=True,text=True,timeout=300)
            self.assertEqual(p.returncode,2,p.stderr)
            self.assertEqual(json.loads(p.stdout)["mode"],"blocked")
