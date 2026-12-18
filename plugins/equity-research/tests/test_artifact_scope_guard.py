import sys,tempfile,unittest
from pathlib import Path
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from artifact_scope_guard import assess
from factual_fallback import brief,LABEL
from test_factual_fallback import sample
class ScopeGuardTests(unittest.TestCase):
    def test_fallback_and_tsmc_style_bypass(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"brief.md"
            path.write_text(brief(*sample()))
            self.assertEqual(assess(path)["status"],"screened_candidate")
            path.write_text(LABEL+"\n## Investment thesis\n## Counter-thesis")
            self.assertIn("advanced_content_suspected",assess(path)["issues"])
    def test_html_and_office_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);html=root/"note.html"
            html.write_text("<h2>Investment <b>thesis</b></h2><script>1</script>")
            self.assertIn("active_html",assess(html)["issues"])
            self.assertIn("advanced_content_suspected",assess(html)["issues"])
            for fmt,name in (("docx","word/document.xml"),("pptx","ppt/slides/slide1.xml"),("xlsx","xl/sharedStrings.xml")):
                path=root/("note."+fmt)
                with ZipFile(path,"w") as z:z.writestr(name,"<root><t>Counter-thesis</t></root>")
                r=assess(path)
                self.assertIn("advanced_content_suspected",r["issues"])
                self.assertIn("fallback_format_not_permitted",r["issues"])
    def test_pdf_text(self):
        try:from reportlab.pdfgen import canvas
        except ImportError:self.skipTest("Reporting runtime required")
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"note.pdf";c=canvas.Canvas(str(path));c.drawString(72,720,"Investment thesis");c.save()
            self.assertIn("advanced_content_suspected",assess(path)["issues"])
