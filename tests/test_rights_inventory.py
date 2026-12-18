import importlib.metadata as md
import sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from rights_inventory import constraints,dependency_rows

class RightsInventoryTests(unittest.TestCase):
    def test_matching_metadata_is_not_permission(self):
        rows=dependency_rows({"example":"1.2"},lambda _:{"Version":"1.2","License-Expression":"MIT"})
        self.assertEqual(rows[0]["license_expression"],"MIT")
        self.assertEqual(rows[0]["rights_review"],"unreviewed")
        self.assertIsNone(dependency_rows({"example":"1.2"},lambda _:{"Version":"1.3","License":"MIT"})[0]["license_field"])
        def missing(name):raise md.PackageNotFoundError(name)
        self.assertEqual(dependency_rows({"example":"1"},missing)[0]["metadata_status"],"not_observed")
    def test_exact_constraints(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"pins.txt";p.write_text("A_B==1.2\n")
            self.assertEqual(constraints(p),{"a-b":"1.2"})
            p.write_text("a-b==1\nA_B==2\n")
            with self.assertRaises(ValueError):constraints(p)
