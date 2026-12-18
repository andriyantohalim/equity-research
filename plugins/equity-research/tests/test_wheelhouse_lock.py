import hashlib,json,sys,tempfile,unittest,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from wheelhouse_lock import verify
class WheelhouseTests(unittest.TestCase):
    def test_hash_bound_inventory_and_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);folder=root/"wheels";folder.mkdir()
            name="sample-1.0-py3-none-any.whl";wheel=folder/name;wheel.write_bytes(b"synthetic wheel bytes")
            digest=hashlib.sha256(wheel.read_bytes()).hexdigest()
            manifest={"version":1,"wheels":[{"filename":name,"sha256":digest}]}
            self.assertEqual(verify(folder,manifest,{"sample":"1.0"}),"sample==1.0 --hash=sha256:"+digest+"\n")
            path=root/"manifest.json";path.write_text(json.dumps(manifest));pins=root/"pins.txt";pins.write_text("sample==1.0\n")
            args=[sys.executable,str(ROOT/"scripts/wheelhouse_lock.py"),"--wheelhouse",str(folder),"--manifest",str(path),"--manifest-sha256",hashlib.sha256(path.read_bytes()).hexdigest(),"--constraints",str(pins),"--out",str(root/"lock.txt")]
            self.assertEqual(subprocess.run(args,capture_output=True,timeout=30).returncode,0)
            wheel.write_bytes(b"tampered")
            with self.assertRaises(ValueError):verify(folder,manifest,{"sample":"1.0"})
            self.assertEqual(subprocess.run(args,capture_output=True,timeout=30).returncode,2)
    def test_missing_or_extra_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):verify(tmp,{"version":1,"wheels":[]},{"sample":"1"})
