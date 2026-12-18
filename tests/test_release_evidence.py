import hashlib,json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from release_evidence import collect,RETAINED
from qualification_manifest import checks,fingerprint
from coverage_gate import CRITICAL
class ReleaseEvidenceTests(unittest.TestCase):
    def fixture(self,root,receipt,coverage=100):
        runs={}
        for py in ("3.11","3.12"):
            folder=root/py;folder.mkdir();runs[py]=folder
            values={name:{"status":"pass"} for name in RETAINED}
            values["coverage.json"]={"meta":{"branch_coverage":True},"files":{name:{"summary":{"covered_lines":coverage,"num_statements":100,"covered_branches":coverage,"num_branches":100}} for name in CRITICAL}}
            values["package/package-receipt.json"]=receipt
            values["package/reproducibility.json"]={"status":"reproducible_staging_only","revision":receipt["revision"],"archive_sha256":receipt["archive_sha256"]}
            values["dependency-evidence.json"]={"unobserved":[]}
            hashes={}
            for name,value in values.items():
                path=folder/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value))
                hashes[name]=hashlib.sha256(path.read_bytes()).hexdigest()
            record={"version":2,"revision":receipt["revision"],"python":py+".1","clean_checkout":True,"status":"pass","manifest_sha256":fingerprint(py),"checks":[dict(x,exit_code=x["expected_exit"],status="pass",skipped=False) for x in checks(py)],"evidence_files":hashes}
            (folder/"regression.json").write_text(json.dumps(record))
        return runs
    def test_complete_and_tampered(self):
        with tempfile.TemporaryDirectory() as tmp,patch("release_evidence.verify_archive"):
            root=Path(tmp);archive=root/"candidate.zip";archive.write_bytes(b"synthetic")
            receipt={"revision":"a"*40,"archive_sha256":hashlib.sha256(archive.read_bytes()).hexdigest()}
            runs=self.fixture(root,receipt)
            self.assertEqual(collect(receipt,archive,runs)["status"],"local_targets_met")
            (runs["3.11"]/"coverage.json").write_text("{}")
            with self.assertRaises(ValueError):collect(receipt,archive,runs)
    def test_low_coverage_never_qualifies(self):
        with tempfile.TemporaryDirectory() as tmp,patch("release_evidence.verify_archive"):
            root=Path(tmp);archive=root/"candidate.zip";archive.write_bytes(b"synthetic")
            receipt={"revision":"a"*40,"archive_sha256":hashlib.sha256(archive.read_bytes()).hexdigest()}
            self.assertEqual(collect(receipt,archive,self.fixture(root,receipt,80))["status"],"blocked")
