import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from runtime_compatibility import matrix,PYTHON_VERSIONS,SUPPORTED
from runtime_profile import SUPPORTED as runtime_supported
class CompatibilityTests(unittest.TestCase):
    def test_runtime_and_matrix_agree(self):
        self.assertEqual(runtime_supported,SUPPORTED)
        self.assertEqual({r["python"] for r in matrix()["include"]},set(PYTHON_VERSIONS))
        self.assertEqual(len(matrix()["include"]),4)
        for version in PYTHON_VERSIONS:self.assertTrue((ROOT/"constraints"/("ci-"+version+".txt")).is_file())
    def test_primary_matrix_drift(self):
        workflow=(ROOT.parents[1]/".github/workflows/equity-research-checks.yml").read_text()
        self.assertIn("python: ["+", ".join("'"+v+"'" for v in PYTHON_VERSIONS)+"]",workflow)
