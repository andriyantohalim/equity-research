import sys,unittest,tempfile,importlib.util
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
ROOT=Path(__file__).resolve().parents[1]
@unittest.skipUnless(all(importlib.util.find_spec(k) for k in ("matplotlib","mplfinance","reportlab","pypdf","PIL","jinja2")),"optional reporting dependencies missing")
class ReportV3E2E(unittest.TestCase):
    def test_standard_reader_with_structured_exhibits(self):
        from research import read,validate
        from render import reports
        from verify_reports import verify_directory
        d=read(ROOT/"examples/report-v3-synthetic.json")
        self.assertFalse(validate(d)["errors"],validate(d))
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            result=reports(d,out,["pdf","html"])
            self.assertFalse(result["errors"],result)
            self.assertEqual(read(out/"report-model.json")["reader_profile"],"standard")
            self.assertEqual(verify_directory(out,required={"pdf","html"})["status"],"pass")
            expected={"price-recent.png","price-benchmark.png","price-return-distribution.png","financial-annual-dashboard.png",
                      "financial-quarterly-dashboard.png","earnings-eps-consensus.png","business-business-revenue.png",
                      "valuation-conditional-ranges.png","macro-series-1.png","event-price-history.png","event-calendar.png"}
            for export in read(out/"report-quality.json")["exports"]:
                self.assertTrue(expected<=set(export["exhibits"]["selected"]),export)
                self.assertEqual(export["embedded_images"],len(export["exhibits"]["selected"]))
    def test_partial_without_prices_remains_factual(self):
        from research import read
        from render import reports
        d=read(ROOT/"examples/synthetic.json");d["prices"]=[]
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            result=reports(d,out,["pdf","html"])
            self.assertFalse(result["errors"],result)
            for export in read(out/"report-quality.json")["exports"]:
                self.assertNotIn("price-recent.png",export["exhibits"]["selected"])
                self.assertIn("financial-annual-dashboard.png",export["exhibits"]["selected"])
