import sys,tempfile,unittest
from pathlib import Path
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from debug_archive import export,verify
from debug_config import configure
def sample():
    return {"config":configure("both","copilot","host_only"),"environment":{"plugin_version":"0.99.11","python":"3.12.1","runtime_profile":"full","installation_status":"local_checks_pass","path":"/private/home"},"trace":[],"local_checks":[{"check":"policy","status":"pass","duration_ms":1,"private":"secret"}],"review_codes":[],"raw_prompt":"private prompt","source_url":"https://example.com/private"}
class ArchiveTests(unittest.TestCase):
    def test_projection_and_verify(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"debug.zip"
            export(sample(),path)
            self.assertEqual(verify(path)["status"],"hashes_match")
            with ZipFile(path) as z:
                data=b"".join(z.read(n) for n in z.namelist())
                self.assertNotIn(b"private",data)
                self.assertNotIn(b"secret",data)
            with self.assertRaises(FileExistsError):export(sample(),path)
            with ZipFile(path,"a") as z:z.writestr("../unsafe","bad")
            with self.assertRaises(ValueError):verify(path)
    def test_invalid_version_cannot_export(self):
        record=sample();record["environment"]["python"]="private"
        with tempfile.TemporaryDirectory() as tmp,self.assertRaises(ValueError):export(record,Path(tmp)/"debug.zip")
