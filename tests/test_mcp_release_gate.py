import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from mcp_release_gate import assess,template
from mcp_host_evidence import HOSTS,CHECKS
class MCPReleaseTests(unittest.TestCase):
    def test_no_claim_without_actual_evidence(self):
        rev="a"*40;archive="b"*64;row=template(rev,archive)
        self.assertEqual(assess(None,rev,archive)["status"],"blocked")
        self.assertEqual(assess(row,rev,archive)["status"],"blocked")
        with self.assertRaises(ValueError):assess(row,"c"*40,archive)
        row["image_digest"]="sha256:"+"d"*64
        for v in row["checks"].values():v.update(status="pass",reviewer="Synthetic fixture",evidence_sha256="e"*64)
        for v in row["protocols"].values():v.update(stdio="pass",http="pass",evidence_sha256="f"*64)
        self.assertEqual(assess(row,rev,archive)["status"],"blocked")
        for i,h in enumerate(HOSTS):
            for j in range(3):
                n=i*3+j
                row["host_records"].append(dict(host=h,revision=rev,archive_sha256=archive,run_id=str(n),app_version="test",reviewer="fixture",trace_sha256=f"{n:064x}",artifact_sha256="c"*64,receipt_sha256="d"*64,synthetic_sha256="e"*64,checks=dict.fromkeys(CHECKS,"pass"),fcf=130))
        self.assertEqual(assess(row,rev,archive)["status"],"recorded_candidate")
        row["checks"]["oauth_discovery_and_authorization"]["status"]="unreviewed"
        self.assertEqual(assess(row,rev,archive)["status"],"blocked")
