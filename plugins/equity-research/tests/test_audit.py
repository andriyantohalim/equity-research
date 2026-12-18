import sys
import unittest
import tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from audit import sha_file,report_audit,reject_overwrite

class AuditTests(unittest.TestCase):
    def test_hashes_and_input_protection(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"x.txt"
            path.write_text("one")
            first=sha_file(path)
            model={"policy_sha256":"a"*64,"rating":"NO_RATING","publication_status":"partial","guardrails":[]}
            from research import read
            snapshot=read(Path(__file__).resolve().parents[1]/"examples/synthetic.json")
            a=report_audit(snapshot,None,model,temp,[path])
            self.assertEqual(a["reproducibility"]["snapshot_sha256"],a["snapshot_sha256"])
            with self.assertRaises(ValueError):
                report_audit({},None,model,temp,[path])
            self.assertEqual(a["artifacts"][0]["sha256"],first)
            path.write_text("two")
            self.assertNotEqual(sha_file(path),first)
            with self.assertRaises(ValueError):
                reject_overwrite(path,path)
