import json
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research import read
from capability_gate import configure, request_digest, NOTICE_VERSION, ACCEPT
from scoped_report import build_scoped_report, scope_for
from scoped_export import export, verify, extract, SUFFIX

class ScopedReportTests(unittest.TestCase):
    def setUp(self):
        self.d=read(ROOT/"examples/synthetic.json")
        self.d["sections"]=[{"title":"Risk Analysis","section_id":"risk","claims":[{"kind":"fact","text":"Synthetic material risk","source_ids":["fixture"]}]}]
        self.request=configure("advanced_research",["balanced_thesis"],scope_for(self.d))
        self.ack={"notice_version":NOTICE_VERSION,"request_sha256":request_digest(self.request),"user_reply":ACCEPT}

    def test_selected_sections_and_baseline(self):
        text=build_scoped_report(self.d,self.request,self.ack)
        self.assertIn("## Research Thesis",text)
        self.assertIn("Synthetic material risk",text)
        self.assertNotIn("## Bull, Base and Bear Scenarios",text)
        self.assertNotIn("## Valuation Analysis",text)
        self.assertNotIn("NO_RATING",text)
        self.assertIn("## Disclaimer",text)

    def test_standard_valuation_without_scenarios(self):
        request=configure("standard_research",["conditional_valuation"],scope_for(self.d))
        text=build_scoped_report(self.d,request)
        self.assertIn("## Valuation Analysis",text)
        self.assertIn("Base conditional DCF",text)
        self.assertNotIn("## Bull, Base and Bear Scenarios",text)

    def test_missing_ack_or_scope_blocks(self):
        with self.assertRaises(ValueError):
            build_scoped_report(self.d,self.request)
        changed=configure("advanced_research",["balanced_thesis"],"Other issuer")
        ack={**self.ack,"request_sha256":request_digest(changed)}
        with self.assertRaises(ValueError):
            build_scoped_report(self.d,changed,ack)

    def test_cli_e2e(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            paths={}
            for name,data in (("snapshot",self.d),("config",self.request),("ack",self.ack)):
                paths[name]=folder/(name+".json")
                paths[name].write_text(json.dumps(data),encoding="utf-8")
            out=folder/"research.md"
            cmd=[sys.executable,str(ROOT/"scripts/scoped_report.py"),"--input",str(paths["snapshot"]),"--configuration",str(paths["config"]),"--out",str(out)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,2)
            self.assertFalse(out.exists())
            result=subprocess.run(cmd+["--acknowledgement",str(paths["ack"])],capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr+result.stdout)
            self.assertIn("Synthetic material risk",out.read_text())
            self.assertNotIn("## Valuation Analysis",out.read_text())
            self.assertEqual(subprocess.run(cmd+["--acknowledgement",str(paths["ack"])],capture_output=True).returncode,2)

    @unittest.skipUnless(all(importlib.util.find_spec(x) for x in ("docx","xlsxwriter","pptx","reportlab","pypdf")), "optional report dependencies missing")
    def test_all_scoped_formats(self):
        with tempfile.TemporaryDirectory() as tmp:
            for fmt in ("html","docx","pdf","xlsx","pptx"):
                with self.subTest(fmt=fmt):
                    request=configure("advanced_research",["balanced_thesis"],scope_for(self.d,fmt))
                    ack={**self.ack,"request_sha256":request_digest(request)}
                    with self.assertRaises(ValueError):
                        build_scoped_report(self.d,request,self.ack,output=fmt)
                    text=build_scoped_report(self.d,request,ack,output=fmt)
                    target=Path(tmp)/("report"+SUFFIX[fmt])
                    export(text,target,fmt)
                    verify(text,target,fmt)
                    self.assertIn("Synthetic material risk"," ".join(extract(target,fmt).split()))
                    self.assertNotIn("Valuation Analysis",extract(target,fmt))
                    self.assertNotIn("NO_RATING",extract(target,fmt))
                    from thesis import DISCLAIMER
                    from scoped_export import compact
                    self.assertEqual(compact(extract(target,fmt)).count(compact(DISCLAIMER)),1)
                    if fmt=="pdf":
                        from pypdf import PdfReader
                        pages=PdfReader(target).pages
                        self.assertIn(compact(DISCLAIMER),compact(pages[-1].extract_text()))
                    if fmt=="pptx":
                        from pptx import Presentation
                        slide=Presentation(target).slides[-1]
                        self.assertIn(compact(DISCLAIMER),compact(" ".join(s.text for s in slide.shapes if s.has_text_frame)))
