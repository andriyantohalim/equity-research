import sys,unittest,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"scripts"))
from research import read
from render import docx_report
from report_model import build_report
from output_guard import verify_export
class WordReaderTests(unittest.TestCase):
    def test_partial_uses_reader_view(self):
        from docx import Document
        d=read(ROOT/"examples/synthetic.json")
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp)/"report.docx";docx_report(d,target,[])
            verify_export(target,"docx",build_report(d))
            titles=[p.text for p in Document(target).paragraphs if p.style.name=="Heading 1"]
            self.assertIn("Company Overview",titles)
            self.assertNotIn("Research Thesis",titles)
            self.assertEqual(titles[-1],"Disclaimer")
