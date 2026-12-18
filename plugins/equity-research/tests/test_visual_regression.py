import sys,unittest,tempfile,importlib.util
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
class VisualRegressionTests(unittest.TestCase):
    @unittest.skipUnless(all(importlib.util.find_spec(k) for k in ("matplotlib","PIL")),"optional reporting dependencies missing")
    def test_chart_deterministic_and_nonblank(self):
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from PIL import Image,ImageChops
        from report_charts import save_chart
        from report_quality import inspect_chart
        with tempfile.TemporaryDirectory() as tmp:
            a,b,blank=[Path(tmp)/n for n in ("a.png","b.png","blank.png")]
            def make():
                fig,ax=plt.subplots(figsize=(5,3))
                ax.plot([1,2,3],[2,4,3]);ax.set_title("Synthetic")
                return fig
            for p in (a,b):
                save_chart(plt,p,make);inspect_chart(p)
            with Image.open(a) as x,Image.open(b) as y:
                self.assertIsNone(ImageChops.difference(x.convert("RGB"),y.convert("RGB")).getbbox())
            Image.new("RGB",(300,300),"white").save(blank)
            with self.assertRaises(ValueError):inspect_chart(blank)
    @unittest.skipUnless(all(importlib.util.find_spec(k) for k in ("reportlab","pypdfium2")),"optional dev dependencies missing")
    def test_pdf_raster_smoke(self):
        from reportlab.pdfgen import canvas
        from visual_qa import pdf_pages
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"a.pdf"
            c=canvas.Canvas(str(p));c.drawString(50,500,"Synthetic");c.showPage();c.save()
            self.assertEqual(len(pdf_pages(p)),1)
