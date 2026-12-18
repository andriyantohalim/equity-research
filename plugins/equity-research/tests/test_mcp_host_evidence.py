import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from mcp_host_evidence import assess,HOSTS,CHECKS
class HostEvidenceTests(unittest.TestCase):
    def test_missing_and_duplicate(self):
        self.assertEqual(assess([],"a"*40,"b"*64)["status"],"blocked")
        rows=[]
        for i,host in enumerate(HOSTS):
            for j in range(3):
                n=i*3+j
                rows.append(dict(host=host,revision="a"*40,archive_sha256="b"*64,run_id=str(n),app_version="test",reviewer="fixture",
                    trace_sha256=f"{n:064x}",artifact_sha256="c"*64,receipt_sha256="d"*64,synthetic_sha256="e"*64,
                    checks=dict.fromkeys(CHECKS,"pass"),fcf=130))
        self.assertEqual(assess(rows,"a"*40,"b"*64)["status"],"recorded_candidate")
        self.assertEqual(assess(rows[:-1],"a"*40,"b"*64)["status"],"blocked")
        rows[0]["checks"]["installation"]="blocked"
        self.assertEqual(assess(rows,"a"*40,"b"*64)["status"],"blocked")
        rows[1]["trace_sha256"]=rows[0]["trace_sha256"]
        with self.assertRaises(ValueError):assess(rows,"a"*40,"b"*64)
