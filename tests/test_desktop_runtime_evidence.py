import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from desktop_runtime_evidence import assess,HOSTS,TARGETS,CHECKS
class DesktopEvidenceTests(unittest.TestCase):
    def test_incomplete_and_repeated_evidence(self):
        rev="a"*40;expected={h+"/"+t:"b"*64 for h in HOSTS for t in TARGETS}
        self.assertEqual(assess([],rev,expected)["status"],"blocked")
        records=[]
        for h in HOSTS:
            for t in TARGETS:
                for _ in range(3):
                    n=len(records)
                    records.append(dict(host=h,target=t,revision=rev,candidate_receipt_sha256="b"*64,run_id=str(n),app_version="fixture",reviewer="synthetic",trace_sha256=f"{n:064x}",artifact_sha256="c"*64,runtime_receipt_sha256="d"*64,checks=dict.fromkeys(CHECKS,"pass")))
        self.assertEqual(assess(records,rev,expected)["status"],"recorded_candidate")
        self.assertEqual(assess(records[:-1],rev,expected)["status"],"blocked")
        records[0]["checks"]["approved_provision"]="blocked"
        self.assertEqual(assess(records,rev,expected)["status"],"blocked")
        records[1]["trace_sha256"]=records[0]["trace_sha256"]
        with self.assertRaises(ValueError):assess(records,rev,expected)
