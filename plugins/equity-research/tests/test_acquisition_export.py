import sys,unittest,tempfile,json,hashlib,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research import read
from acquisition_export import export
class AcquisitionExportTests(unittest.TestCase):
    def test_roundtrip_and_reproducibility(self):
        d=read(ROOT/"examples/synthetic.json")
        with tempfile.TemporaryDirectory() as tmp:
            a=Path(tmp)/"a.zip";b=Path(tmp)/"b.zip"
            export(d,a);export(d,b)
            self.assertEqual(a.read_bytes(),b.read_bytes())
            with zipfile.ZipFile(a) as z:
                self.assertEqual(json.loads(z.read("research.json")),d)
                manifest=json.loads(z.read("manifest.json"))
                for name,h in manifest["files"].items():self.assertEqual(hashlib.sha256(z.read(name)).hexdigest(),h)
                self.assertIsNone(z.testzip())
            with self.assertRaises(ValueError):export(d,a)
