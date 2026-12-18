import json,sys,subprocess,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research import read
from capability_gate import configure,ACCEPT
from acknowledgement_flow import prepare
from scoped_report import scope_for
from qualified_report import verify_delivery
from host_delivery_acceptance import assess
from runtime_profile import doctor
class HostDeliveryTests(unittest.TestCase):
    def test_invalid_host_record(self):
        with self.assertRaises(ValueError):assess("missing","missing",{}, {})
    def test_tsmc_regression_advanced_pdf_cli(self):
        if doctor()["profile"] not in ("full","dev"):self.skipTest("Full runtime required")
        d=read(ROOT/"examples/synthetic_full.json")
        source_id="fixture-full"
        d["investment_thesis"]={"thesis":"Synthetic growth hypothesis.","counter_thesis":"Synthetic demand uncertainty.","confidence_rationale":"Fictional inputs only.",
          "bullish_considerations":[{"text":"Synthetic operating cash flow.","skill":"fundamental-analysis","source_ids":[source_id]}],
          "bearish_considerations":[{"text":"Synthetic capital intensity.","skill":"equity-risk-analysis","source_ids":[source_id]}],
          "invalidation_conditions":["Fictional demand changes."],"limitations":["Not real market data."]}
        req=configure("advanced_research",["balanced_thesis","scenarios"],scope_for(d,"pdf"))
        pending=prepare(req,"synthetic-test",1)
        reply=dict(conversation_id="synthetic-test",turn=2,role="user",text=ACCEPT)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for name,obj in (("input",d),("config",req),("pending",pending),("reply",dict(reply,text="Acknowledge — include thesis + scenarios (advanced); PDF"))):
                (root/(name+".json")).write_text(json.dumps(obj))
            out=root/"report"
            args=[sys.executable,str(ROOT/"scripts/qualified_report.py"),"--input",str(root/"input.json"),"--configuration",str(root/"config.json"),"--pending",str(root/"pending.json"),"--reply",str(root/"reply.json"),"--out",str(out),"--format","pdf"]
            self.assertEqual(subprocess.run(args,capture_output=True,timeout=60).returncode,2)
            self.assertFalse(out.exists())
            (root/"reply.json").write_text(json.dumps(reply))
            run=subprocess.run(args,capture_output=True,text=True,timeout=900)
            self.assertEqual(run.returncode,0,run.stdout+run.stderr)
            self.assertEqual(subprocess.run(args+["--verify"],capture_output=True,timeout=120).returncode,0)
            from scoped_export import extract
            text=extract(out/"research.pdf","pdf")
            self.assertIn("Engine-executed research",text)
            self.assertIn("Bull, Base and Bear Scenarios",text)
            self.assertNotIn(pending["request_sha256"][:8],text)
            obs=dict(host="copilot",app_version="synthetic test",model="synthetic test",plugin_version=read(ROOT/"plugin.json")["version"],revision="a"*40,archive_sha256="b"*64,trace_sha256="c"*64,reviewer="synthetic test",trace_reference="synthetic trace")
            result=assess(root/"input.json",out,req,obs,pending=pending,reply=reply,fmt="pdf")
            self.assertEqual(result["host_acceptance"],"not_established")
            with (out/"research.pdf").open("ab") as f:f.write(b"tampered")
            with self.assertRaises(ValueError):verify_delivery(root/"input.json",out,req,pending=pending,reply=reply,fmt="pdf")
