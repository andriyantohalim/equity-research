import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from html_explorer import price_explorer
class HTMLExplorerTests(unittest.TestCase):
    def test_empty_and_escaped_data(self):
        self.assertEqual(price_explorer({"prices":[]}),"")
        d={"prices":[{"date":"2026-12-01","open":1,"high":2,"low":1,"close":2,"volume":100,"source_id":"<script>x</script>"}],"security":{"currency":"USD"},"price_basis":"raw"}
        s=price_explorer(d)
        self.assertIn("<svg",s);self.assertIn("<title>2026-12-01",s)
        self.assertIn("&lt;script&gt;",s);self.assertNotIn("<script>",s)
