import sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from dependency_lock import pins,verify

class DependencyLockTests(unittest.TestCase):
    def test_exact_pins_and_mismatch(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"constraints.txt";p.write_text("Example_Package==1.2.3\n")
            self.assertEqual(verify(p,lambda _: "1.2.3"),[])
            self.assertTrue(verify(p,lambda _: "1.2.4"))
            for text in ("pkg>=1","pkg==1\nPKG==2",""):
                p.write_text(text)
                with self.assertRaises(ValueError):pins(p)
    def test_both_ci_locks(self):
        for py in ("3.11","3.12"):
            p=pins(ROOT/"constraints"/("ci-"+py+".txt"))
            for name in ("numpy","matplotlib","cryptography","jsonschema","hypothesis"):
                self.assertIn(name,p)
