import sys,tempfile,unittest
from pathlib import Path
from zipfile import ZipFile,ZipInfo
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from render_determinism import normalize_ooxml,EPOCH
class DeterminismTests(unittest.TestCase):
    def test_zip_order_and_timestamps(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);one=root/"a.docx";two=root/"b.docx"
            for path,order,year in ((one,["a","b"],2025),(two,["b","a"],2026)):
                with ZipFile(path,"w") as z:
                    for name in order:z.writestr(ZipInfo(name,(year,1,1,0,0,0)),name.encode())
                normalize_ooxml(path)
            self.assertEqual(one.read_bytes(),two.read_bytes())
            with ZipFile(one) as z:
                self.assertEqual(z.namelist(),["a","b"])
                self.assertEqual(z.read("a"),b"a")
    def test_metadata_epoch_is_fixed(self):
        self.assertEqual(EPOCH.year,2000)
