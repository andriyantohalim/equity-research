"""Synthetic subprocess integration; does not claim installed desktop host acceptance."""
import json,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from runtime_profile import doctor
from capability_gate import configure
from scoped_report import scope_for
from qualified_report import produce,verify_delivery
from cross_format_delivery import compare
from research import read

class RuntimeDeliveryE2E(unittest.TestCase):
    def test_real_bootstrap_and_session(self):
        if doctor()["profile"] not in ("full","dev"):self.skipTest("Full runtime required")
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=ROOT/"examples/synthetic.json";out=root/"session"
            args=[sys.executable,str(ROOT/"scripts/runtime_bootstrap.py"),"--candidate",sys.executable,"--action","session","--input",str(source),"--out",str(out),"--command","fundamentals"]
            result=subprocess.run(args,capture_output=True,text=True,timeout=900)
            self.assertEqual(result.returncode,0,result.stdout+result.stderr)
            record=json.loads(result.stdout)
            self.assertEqual(record["delivery_state"],"engine_session_completed")
            self.assertEqual(record["delivery"]["result"]["execution_level"],"engine_executed")
            self.assertTrue((out/"fundamentals/execution-receipt.json").is_file())
            self.assertEqual(record["host_acceptance"],"not_established")
    def test_verified_report_pair_and_artifact_tampering(self):
        if doctor()["profile"] not in ("full","dev"):self.skipTest("Full runtime required")
        source=ROOT/"examples/synthetic.json";snapshot=read(source)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);entries=[]
            for fmt in ("html","pdf"):
                out=root/fmt;request=configure("standard_research",["fundamentals"],scope_for(snapshot,fmt))
                result=produce(source,out,request,fmt=fmt)
                self.assertEqual(result["status"],"completed")
                self.assertTrue(result["exhibit_pixels"])
                verified=verify_delivery(source,out,request,fmt=fmt)
                self.assertEqual(verified["delivery_state"],"verified_engine_artifact")
                entries.append({"format":fmt,"directory":out,"request":request,"pending":None,"reply":None})
            record=compare(source,entries)
            self.assertEqual(record["status"],"verified_local_consistency")
            with (root/"pdf/research.pdf").open("ab") as f:f.write(b"tampered")
            with self.assertRaises(ValueError):compare(source,entries)
    def test_all_visual_renderers_reopen(self):
        if doctor()["profile"] not in ("full","dev"):self.skipTest("Full runtime required")
        from scoped_export import export,verify,SUFFIX
        from qualified_exhibits import render,text_with_exhibits
        from report_model import RESEARCH_NOTICE
        from thesis import DISCLAIMER
        chart=[{"metric":"gross_margin","title":"Gross margin","unit":"ratio","points":[{"period":"2024-12-31","value":.4,"source_id":"fixture"},{"period":"2025-12-31","value":.5,"source_id":"fixture"}]}]
        text=text_with_exhibits("# Synthetic example\n\n## Research conclusion\n\n"+RESEARCH_NOTICE+"\n\n## Disclaimer\n\n"+DISCLAIMER+"\n",chart)
        images=render(chart)
        with tempfile.TemporaryDirectory() as tmp:
            for fmt in ("html","pdf","docx","xlsx","pptx"):
                with self.subTest(fmt=fmt):
                    path=Path(tmp)/("research"+SUFFIX[fmt]);export(text,path,fmt,images)
                    verify(text,path,fmt,images)
                    with self.assertRaises(ValueError):verify(text,path,fmt,render([dict(chart[0],title="Other margin")]))
