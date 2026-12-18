import importlib.util,sys,tempfile,unittest,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from report_inspection import EmbeddedImages,financial_csv,inspect

class ReportInspectionTests(unittest.TestCase):
    def test_external_image_rejected(self):
        with self.assertRaises(ValueError):
            EmbeddedImages().feed('<img src="https://example.com/chart.png">')

    @unittest.skipUnless(all(importlib.util.find_spec(k) for k in ("matplotlib","mplfinance","reportlab","pypdf","PIL","jinja2")),"reporting dependencies missing")
    def test_generated_report_bound_to_snapshot(self):
        from research import read
        from render import reports
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            d=read(ROOT/"examples/synthetic.json")
            result=reports(d,root,["pdf","html"])
            self.assertFalse(result["errors"],result)
            q=inspect(d,root,required={"pdf","html"})
            self.assertEqual(q["status"],"structural_pass")
            self.assertGreater(q["chart_count"],0)
            changed=copy.deepcopy(d);changed["prices"][0]["volume"]+=1
            with self.assertRaises(ValueError):inspect(changed,root,required={"pdf","html"})
            f=root/"charts/financials.csv"
            f.write_text(f.read_text().replace(",1000,",",9999,",1))
            with self.assertRaises(ValueError):financial_csv(d,f)
            with self.assertRaises(ValueError):inspect(d,root,required={"pdf","html"})
