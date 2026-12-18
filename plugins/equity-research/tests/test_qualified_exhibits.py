import sys,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from qualified_exhibits import model,render,text_with_exhibits,expected_images
class ExhibitTests(unittest.TestCase):
    def test_scope_and_actual_bound_rows(self):
        rows=[{"period_end":"2024-12-31","source_id":"fixture","gross_margin":.4},{"period_end":"2025-12-31","source_id":"fixture","gross_margin":.5}]
        with patch("qualified_exhibits.verify_session") as verify,patch("qualified_exhibits.read_json",return_value={"data":rows}) as read:
            self.assertEqual(model({},{"features":["industry"]},"s","d",["fundamentals"]),[])
            read.assert_not_called()
            ex=model({},{"features":["fundamentals"]},"s","d",["fundamentals"])
            self.assertEqual(len(ex),1)
            self.assertEqual(ex[0]["points"][1]["value"],.5)
            self.assertEqual(verify.call_count,2)
            text=text_with_exhibits("# Example\n## Research conclusion\n",ex)
            self.assertIn("50.00%",text)
            self.assertNotIn("DCF",text)
    def test_repeatable_chart_pixels(self):
        try:import matplotlib  # noqa: F401 - availability probe for the reporting runtime
        except ImportError:self.skipTest("Reporting runtime required")
        ex=[{"metric":"gross_margin","title":"Gross margin","unit":"ratio","points":[{"period":"2024-12-31","value":.4,"source_id":"fixture"},{"period":"2025-12-31","value":.5,"source_id":"fixture"}]}]
        self.assertEqual(expected_images(render(ex)),expected_images(render(ex)))
