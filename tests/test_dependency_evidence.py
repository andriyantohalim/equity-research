import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from dependency_evidence import sbom,audit
class DependencyEvidenceTests(unittest.TestCase):
    def test_inventory(self):
        bom,missing=sbom({"sample":"1"},lambda name:{"Version":"1"})
        self.assertEqual(missing,[]);self.assertEqual(bom["components"][0]["purl"],"pkg:pypi/sample@1")
        self.assertEqual(sbom({"sample":"1"},lambda name:{"Version":"2"})[1],["sample"])
    def test_audit_requires_complete_versioned_records(self):
        row={"name":"sample","version":"1","vulns":[]}
        self.assertEqual(audit({"sample":"1"},{"dependencies":[row]})["status"],"no_findings_reported")
        self.assertEqual(audit({"sample":"1"},{"dependencies":[dict(row,vulns=[{"id":"CVE-TEST"}])]})["status"],"findings_present")
        for rows in ([],[dict(row,version="2")],[dict(row,skip_reason="not scanned")],[row,row]):
            with self.assertRaises(ValueError):audit({"sample":"1"},{"dependencies":rows})
