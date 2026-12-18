import sys,unittest,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from research import read
from report_links import Formatter,RichText,safe_url

class ReportLinkTests(unittest.TestCase):
    def setUp(self):self.d=read(Path(__file__).resolve().parents[1]/'examples/synthetic.json')
    def test_safe_emphasis_sources_and_escaping(self):
        f=Formatter(self.d,'pdf')
        s=f.paragraph(RichText('Assumption: <script> & numbers',['fixture'],kind='assumption'))
        self.assertIn('<i><b>Assumption:</b>',s);self.assertIn('&lt;script&gt;',s)
        self.assertIn('href="#ref-1"',s);self.assertNotIn('<script>',s)
        self.assertIn('cite-1',s)
        self.assertNotIn('name="cite-1"',f.paragraph(RichText('Second',['fixture'])))
    def test_reference_uses_actual_url_and_metadata(self):
        self.d['extensions']={'report_sources':{'fixture':{'title':'Synthetic financial statement','publisher':'Example issuer','locator':'Page 3'}}}
        f=Formatter(self.d,'html');r=f.references()[0]
        self.assertIn('Page 3',r);self.assertEqual(r.url,self.d['sources'][0]['url'])
        self.assertIn('id="ref-1"',f.paragraph(r));self.assertIn('https://',f.paragraph(r))
    def test_unsafe_url_and_unknown_citation(self):
        for u in ['javascript:alert(1)','file:///tmp/x','https://u:p@example.com','https://example.com/?token=x']:
            self.assertIsNone(safe_url(u))
        with self.assertRaises(ValueError):Formatter(self.d,'pdf').paragraph(RichText('Claim',['absent']))

    def test_actual_pdf_and_html_navigation(self):
        from render import pdf_report,html_report
        from report_quality import inspect_artifact
        from pypdf import PdfReader
        self.d['sections']=[{'section_id':'company','title':'Company','claims':[{'kind':'fact','text':'Synthetic facts retain their qualification.','source_ids':['fixture']}]}]
        with tempfile.TemporaryDirectory() as t:
            pdf=Path(t)/'report.pdf';page=Path(t)/'report.html'
            pdf_report(self.d,pdf,[]);html_report(self.d,page,[])
            checked=inspect_artifact(pdf,'pdf')
            self.assertGreater(checked['internal_links'],0);self.assertGreater(checked['external_links'],0)
            self.assertTrue(PdfReader(pdf).outline)
            self.assertGreater(inspect_artifact(page,'html')['links'],0)
            text=page.read_text();self.assertIn('<b>Reported:</b>',text)
            self.assertNotIn('NO_RATING',text)
            self.assertLessEqual(len(PdfReader(pdf).pages),4)
            page.write_text(text.replace('href="#ref-1"','href="#broken-target"',1))
            with self.assertRaises(ValueError):inspect_artifact(page,'html')

    def test_reader_references_only_cited_sources_including_cards(self):
        self.d['sources'].append(dict(self.d['sources'][0],id='uncited',url='https://example.org/unused'))
        from render import html_report
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'research.html';html_report(self.d,path,[])
            text=path.read_text()
            self.assertIn('id="ref-1"',text)
            self.assertNotIn('https://example.org/unused',text)
