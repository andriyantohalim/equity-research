import re,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class WorkflowActionPins(unittest.TestCase):
    def test_external_actions_pinned(self):
        for name in ("equity-research-checks.yml","runtime-portability.yml","release-staging.yml"):
            source=(ROOT/".github/workflows"/name).read_text()
            refs=re.findall(r"(?m)^\s*(?:-\s*)?uses:\s*([^\s#]+)",source)
            self.assertTrue(refs)
            for ref in refs:self.assertRegex(ref,r"^actions/[a-z-]+@[a-f0-9]{40}$")
