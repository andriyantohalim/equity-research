import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from static_runtime_checks import inspect
class StaticRuntimeTests(unittest.TestCase):
    def test_unsafe_constructs(self):
        self.assertEqual(inspect("subprocess.run(['python'],shell=False)","fixture"),[])
        for source in ("eval('1')","exec('x=1')","os.system('test')","subprocess.run('test',shell=True)"):
            self.assertTrue(inspect(source,"fixture"))
        with self.assertRaises(SyntaxError):inspect("def invalid(","fixture")
