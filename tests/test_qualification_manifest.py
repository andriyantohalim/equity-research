import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from qualification_manifest import checks,fingerprint,complete
class QualificationManifestTests(unittest.TestCase):
    def test_complete_exact_plan(self):
        spec=checks("3.12")
        self.assertEqual(len({x["id"] for x in spec}),len(spec))
        rows=[dict(x,exit_code=x["expected_exit"],status="pass",skipped=False) for x in spec]
        record={"version":2,"python":"3.12.1","manifest_sha256":fingerprint("3.12"),"checks":rows}
        self.assertTrue(complete(record))
        self.assertFalse(complete(dict(record,checks=rows[:-1])))
        self.assertFalse(complete(dict(record,manifest_sha256="0"*64)))
        for i,row in enumerate(rows):
            if row["id"]=="deny_publication":
                self.assertEqual(row["expected_exit"],2)
                changed=list(rows);changed[i]=dict(row,exit_code=0)
                self.assertFalse(complete(dict(record,checks=changed)))
        self.assertFalse(complete(dict(record,checks=[dict(rows[0],skipped=True),*rows[1:]])))
