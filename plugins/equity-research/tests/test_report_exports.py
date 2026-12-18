import importlib.util
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from xml.etree import ElementTree
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from research import read
from report_model import build_report, FRONT, RESEARCH_NOTICE
from render import report_blocks
from thesis import DISCLAIMER

ROOT=Path(__file__).resolve().parents[1]

class ReportExportTests(unittest.TestCase):
    def setUp(self):
        self.d=read(ROOT/"examples/synthetic.json")

    def test_shared_blocks(self):
        m=build_report(self.d)
        blocks=list(report_blocks(self.d,m,[]))
        self.assertEqual(tuple(b[1] for b in blocks[:5]),FRONT)
        self.assertNotIn(DISCLAIMER,blocks[4][2])
        self.assertEqual(blocks[-1][1],"Disclaimer")
        titles=[b[1] for b in blocks]
        self.assertGreater(titles.index("DCF estimates"),titles.index("Research Conclusion"))
        self.assertIn("DCF forecast discount schedule",titles)
        self.assertIn("Observed market valuation",titles)

    @unittest.skipUnless(all(importlib.util.find_spec(x) for x in ("matplotlib","docx","xlsxwriter","pptx","reportlab","pypdf","PIL","mplfinance")), "optional report dependencies missing")
    def test_export_order_and_model(self):
        from render import reports
        from docx import Document
        from pptx import Presentation
        with tempfile.TemporaryDirectory() as temp:
            out=Path(temp)
            result=reports(self.d,out,["docx","xlsx","pptx","pdf","html"])
            self.assertFalse(result["errors"],result)
            self.assertEqual(result["rating"],"NO_RATING")
            quality=read(out/"report-quality.json")
            self.assertEqual(quality["status"],"structural_pass")
            self.assertEqual(quality["visual_review"],"not_run")
            self.assertEqual(quality["usefulness"]["status"],"independent_review_required")
            self.assertIsNone(quality["usefulness"]["score"])
            self.assertEqual(len(quality["exports"]),5)
            for export in quality["exports"]:
                if export["format"] in ("pdf","html"):
                    a=export["exhibits"]
                    self.assertEqual(export["embedded_images"],len(a["selected"]))
                    self.assertEqual(set(a["generated"]),set(a["selected"]) | set(a["not_selected"]))
            self.assertEqual(read(out/"research-audit.json")["theme_version"],"institutional-3.0")
            manifest=read(out/"charts/chart-manifest.json")
            records={r["file"]:r for r in manifest["charts"]}
            self.assertIn("price-recent.png",records)
            self.assertTrue(records["price-recent.png"]["source_ids"])
            from chart_provenance import sources
            self.assertEqual(sources(out/"charts/price-recent.png",self.d),records["price-recent.png"]["source_ids"])
            m=read(out/"report-model.json")
            self.assertEqual(m["rating"],"NO_RATING")
            text=(out/"research.html").read_text()
            expected=[text.index("<h2>"+x+"</h2>") for x in ("Executive Summary","Company Overview","Research Conclusion","Sources","Disclaimer")]
            self.assertEqual(expected,sorted(expected))
            self.assertEqual(text.count(DISCLAIMER),1)
            self.assertIn("Market Snapshot",text)
            self.assertIn("Explore historical price observations",text)
            self.assertIn("View exact OHLCV data and source IDs",text)
            self.assertIn("Historical Close Changes",text)
            self.assertIn("Historical Candlestick Chart and Volume",text)
            from pypdf import PdfReader
            pdf_text=" ".join(page.extract_text() or "" for page in PdfReader(out/"research.pdf").pages)
            self.assertIn("Historical Candlestick Chart and Volume",pdf_text)
            self.assertIn("Exhibit index",pdf_text)
            self.assertLess(pdf_text.index("Market Snapshot"),pdf_text.index("Exhibit index"))
            for export in quality["exports"]:
                if export["format"] in ("pdf","html"):
                    self.assertIn("price-recent.png",export["exhibits"]["selected"])
                    self.assertIn("price-risk.png",export["exhibits"]["selected"])
                    self.assertIn("financial-performance.png",export["exhibits"]["selected"])
                    self.assertIn("financial-annual-dashboard.png",export["exhibits"]["selected"])
            self.assertNotIn("NO_RATING",text)
            self.assertNotIn("<h2>Research Thesis</h2>",text)
            self.assertGreater(text.rindex(DISCLAIMER),text.index("<h2>Sources</h2>"))
            doc=Document(out/"research.docx")
            paras=[x.text for x in doc.paragraphs]
            self.assertEqual([x for x in paras if x in FRONT],[FRONT[0],FRONT[4]])
            self.assertGreater(paras.index(DISCLAIMER),paras.index("Company Overview"))
            self.assertEqual(paras[-1],DISCLAIMER)
            self.assertIn(RESEARCH_NOTICE,paras)
            self.assertNotIn("NO_RATING"," ".join(paras))
            slides=Presentation(out/"research.pptx")
            titles=[s.shapes.title.text for s in slides.slides if s.shapes.title]
            self.assertEqual([x for x in titles if x in FRONT],[FRONT[0],FRONT[4]])
            self.assertEqual(titles[-1],"Disclaimer")
            slide_text=" ".join(shape.text for slide in slides.slides for shape in slide.shapes if shape.has_text_frame)
            self.assertNotIn("NO_RATING",slide_text)
            self.assertIn(RESEARCH_NOTICE, " ".join(slide_text.split()))
            with zipfile.ZipFile(out/"research.xlsx") as z:
                root=ElementTree.fromstring(z.read("xl/workbook.xml"))
                names=[x.attrib["name"] for x in root.findall(".//{*}sheet")]
                self.assertEqual(names[:2],["Investment Summary","Detailed Research"])
                self.assertEqual(names[-1],"Disclaimer")
                self.assertIn("DCF Forecast",names)
                self.assertIn("Market Valuation",names)
                self.assertIn("Interactive Charts",names)
                charts=[z.read(n).decode() for n in z.namelist() if n.startswith("xl/charts/chart") and n.endswith(".xml")]
                self.assertTrue(any("Prices!" in c and "Observed close" in c for c in charts))
                shared=z.read("xl/sharedStrings.xml").decode()
                self.assertIn(DISCLAIMER,shared)
                self.assertIn(RESEARCH_NOTICE,shared)
                self.assertNotIn("NO_RATING",shared)
            self.assertGreater((out/"research.pdf").stat().st_size,0)
            if importlib.util.find_spec("pypdfium2"):
                from visual_qa import pdf_pages
                self.assertEqual(len(pdf_pages(out/"research.pdf")),len(PdfReader(out/"research.pdf").pages))

    def test_ledger_absence_blocks_publication(self):
        # No final rating merely because a snapshot can be rendered.
        self.assertEqual(build_report(self.d)["rating"],"NO_RATING")
        self.assertIn("Full-research workflow ledger not supplied",build_report(self.d)["issues"])
