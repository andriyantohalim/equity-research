import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from report_quality import receipt,inspect_chart
from report_templates import layout

class ReportQualityTests(unittest.TestCase):
    def test_receipt_is_explicit(self):
        self.assertEqual(receipt([],[],[])["visual_review"],"not_run")
        self.assertEqual(receipt([],[],["error"])["status"],"partial")
        self.assertEqual(layout()["version"],"institutional-3.0")
    @unittest.skipUnless(importlib.util.find_spec("PIL"),"Pillow unavailable")
    def test_chart_integrity(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"chart.png"
            im=Image.new("RGB",(400,300));im.putpixel((10,10),(255,255,255));im.save(p)
            self.assertEqual(inspect_chart(p)["pixels"],[400,300])
            Image.new("RGB",(20,20)).save(p)
            with self.assertRaises(ValueError):
                inspect_chart(p)
