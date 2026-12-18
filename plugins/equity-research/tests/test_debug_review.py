import sys,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from debug_review import inspect
from debug_config import configure
from research import read
class ReviewTests(unittest.TestCase):
    def test_numeric_mismatch_and_missing_evidence(self):
        d=read(ROOT/"examples/synthetic.json")
        c=configure("feedback","copilot","session",["fundamentals"])
        evidence={"claims":[dict(dataset="fundamentals",period=d["financials"][0]["period_end"],metric="fcf",value=999,source_id="fixture",absolute_tolerance=0)],"listing_type":"common_share","listing":None,"primary":None}
        rows,codes=inspect(c,ROOT/"examples/synthetic.json",evidence=evidence)
        self.assertEqual(rows[0]["status"],"fail")
        self.assertIn("numeric_mismatch",codes)
        self.assertNotIn("999",str(codes))
        self.assertEqual(inspect(c)[0][0]["status"],"not_run")
    def test_visual_requires_verified_binding(self):
        c=configure("feedback","copilot","report",fmt="pdf")
        with patch("debug_review.pdf_pages") as raster:
            rows,_=inspect(c,directory="unused",binding_status="fail")
            self.assertEqual(rows[-1]["status"],"not_run")
            raster.assert_not_called()
