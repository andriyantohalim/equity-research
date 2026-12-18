import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"packaging"))
from generate_platform_lock import normalize,generate
class PlatformLockTests(unittest.TestCase):
    def test_continuations_and_denial(self):
        h="a"*64
        data="Num_Py==2.0 \\\n    --hash=sha256:"+h+"\n# comment\nmcp==2.3.0 --hash=sha256:"+h+"\n"
        self.assertEqual(normalize(data),("mcp==2.3.0 --hash=sha256:"+h+"\nnum-py==2.0 --hash=sha256:"+h+"\n").encode())
        for bad in ("numpy>=1","--index-url https://bad.test","numpy==1; os_name=='nt' --hash=sha256:"+h,data+data,"numpy==1 \\\n"):
            with self.assertRaises(ValueError):normalize(bad)
        with self.assertRaises(ValueError):generate("missing","bad","missing","research")
