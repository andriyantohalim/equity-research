import importlib.util,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))

@unittest.skipUnless(all(importlib.util.find_spec(k) for k in ("pypdfium2","matplotlib","mplfinance","reportlab","pypdf","PIL","jinja2")),"reporting dependencies missing")
class DesignQualificationTests(unittest.TestCase):
    def test_actual_rendered_pages_and_unreviewed_record(self):
        from research import read
        from render import reports
        from design_qualification import prepare
        from audit import sha_file
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); report=root/"report"; out=root/"review"
            d=read(ROOT/"examples/synthetic.json")
            result=reports(d,report,["pdf","html"])
            self.assertFalse(result["errors"],result)
            review=prepare(report,out)
            self.assertTrue(review["synthetic"])
            self.assertEqual(review["status"],"independent_review_required")
            self.assertTrue(review["pages"])
            for row in review["pages"]:
                self.assertEqual(sha_file(out/row["file"]),row["sha256"])
            self.assertTrue(all(row["status"]=="unreviewed" for row in review["checks"]))
            with self.assertRaises(ValueError):prepare(report,report/"review")
