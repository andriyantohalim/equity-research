import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from package_public import allowed,PREFIX
class RuntimeDistributionTests(unittest.TestCase):
    def test_runtime_only_constraints(self):
        for py in ("3.11","3.12"):
            self.assertTrue(allowed(PREFIX+"constraints/runtime-"+py+".txt"))
            self.assertFalse(allowed(PREFIX+"constraints/ci-"+py+".txt"))
        self.assertFalse(allowed(PREFIX+"requirements-testing.txt"))
