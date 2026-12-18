import json,sys,tempfile,unittest,subprocess
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import runtime_bootstrap as b
import research_preflight as p
class RuntimeTrustEdges(unittest.TestCase):
    def test_inspect_malformed_and_unsupported(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"python";path.touch()
            for proc,expected in ((SimpleNamespace(stdout="invalid"),"unavailable"),(SimpleNamespace(stdout=json.dumps({"python":"3.9.1","supported_python":False,"profile":"skills_only","groups":{}})),"unsupported"),(SimpleNamespace(stdout=json.dumps({"python":"3.12.1","supported_python":True,"profile":"skills_only","groups":{"reporting":{"available":False}}})),"supported")):
                with patch("runtime_bootstrap.invoke",return_value=proc):
                    self.assertEqual(b.inspect(path)["status"],expected)
            with patch("runtime_bootstrap.invoke",side_effect=subprocess.TimeoutExpired("python",1)):
                self.assertEqual(b.inspect(path)["status"],"unavailable")
            self.assertEqual(b.inspect(path/"missing")["status"],"unavailable")
    def test_preflight_requires_actual_execution_and_exports(self):
        for runtime,expected in (({"core_qualified":True,"execution":{"fundamentals":"pass"},"export_qualified":False},"blocked"),({"core_qualified":True,"execution":{"fundamentals":"fail"},"export_qualified":True},"blocked"),({"core_qualified":True,"execution":{"fundamentals":"pass"},"export_qualified":True},"ready")):
            with patch("research_preflight.qualify",return_value=runtime):
                self.assertEqual(p.preflight(exports=True)["status"],expected)
    def test_candidate_count_and_state_root(self):
        with patch("runtime_bootstrap.discover",return_value=[str(Path.home()/str(i)) for i in range(33)]):
            with self.assertRaises(ValueError):b.candidates()
        self.assertEqual(b.managed_candidate(sys.executable,None)[1]["status"],"state_not_configured")
        with self.assertRaises(ValueError):b.managed_candidate(sys.executable,ROOT)
        with self.assertRaises(ValueError):b.bootstrap([],approved=True)
    def test_managed_result_rejects_unexpected_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            state=Path(tmp);fake=state/"unrelated";fake.touch()
            for record,code in (({"status":"blocked"},2),({"status":"reused","selected_python":str(fake)},0)):
                selected,result=b.managed_candidate(sys.executable,state,call=lambda *a,**k:SimpleNamespace(stdout=json.dumps(record),returncode=code))
                self.assertIsNone(selected);self.assertEqual(result["status"],"blocked")
    def test_actual_preflight_failure(self):
        with patch("runtime_bootstrap.invoke",return_value=SimpleNamespace(returncode=0,stdout="")):
            self.assertEqual(b.actual_preflight(sys.executable)["status"],"blocked")
        def invoke(python,script,args,**kw):
            path=Path(args[args.index("--out")+1])
            path.write_text(json.dumps({"status":"ready","exports_requested":True,"runtime":{"core_qualified":True,"export_qualified":False,"execution":{"fundamentals":"pass","exports":"fail"}}}))
            return SimpleNamespace(returncode=0)
        with patch("runtime_bootstrap.invoke",side_effect=invoke):
            self.assertEqual(b.actual_preflight(sys.executable,True)["status"],"blocked")
