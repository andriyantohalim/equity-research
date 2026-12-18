import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from dependency_lock import pins
# Developer-only pins: test frameworks plus the lint tool. Every other CI pin must also be a runtime pin.
DEVELOPER_ONLY=("hypothesis","pypdfium2","sortedcontainers","ruff")
class RuntimeLockTests(unittest.TestCase):
    def test_runtime_subset(self):
        for py in ("3.11","3.12"):
            runtime=pins(ROOT/"constraints"/("runtime-"+py+".txt"));dev=pins(ROOT/"constraints"/("ci-"+py+".txt"))
            self.assertEqual(runtime,{k:v for k,v in dev.items() if k not in DEVELOPER_ONLY})
            self.assertIn("tzdata",runtime)
