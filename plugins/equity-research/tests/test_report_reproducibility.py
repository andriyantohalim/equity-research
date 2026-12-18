import sys,unittest
from pathlib import Path
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from report_reproducibility import assess,FORMATS
class ReproductionReceiptTests(unittest.TestCase):
    def test_failure_is_blocked(self):
        with self.assertRaises(ValueError):assess(run=lambda *a:SimpleNamespace(returncode=2,stdout=""))
    def test_all_formats_required(self):
        def run(args,work):
            if "verify_reports.py" in str(args[0]):return SimpleNamespace(returncode=0,stdout='{"status":"pass"}')
            dest=Path(args[-1] if "--scoped-worker" in args else args[args.index("--out")+1])
            dest.mkdir()
            for fmt in FORMATS:(dest/("research."+fmt)).write_bytes(fmt.encode())
            return SimpleNamespace(returncode=0,stdout="")
        result=assess(run=run)
        self.assertEqual(result["status"],"pass")
        self.assertEqual(set(result["formats"]["scoped"]),set(FORMATS))
        def drift(args,work):
            r=run(args,work)
            if "--scoped-worker" in args and str(args[-1]).endswith("1"):(Path(args[-1])/"research.pdf").write_bytes(b"changed")
            return r
        self.assertEqual(assess(run=drift)["status"],"blocked")
