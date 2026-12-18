import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class RunnerWorkflowTests(unittest.TestCase):
    def test_isolation_contract(self):
        s=(ROOT/".github/workflows/equity-research-checks.yml").read_text()
        self.assertIn("persist-credentials: false",s)
        self.assertIn("head.repo.full_name != github.repository",s)
        self.assertIn("inputs.linux",s)
        self.assertIn("mktemp -d",s)
        self.assertIn("if: always()",s)
        self.assertNotIn("pull_request_target:",s)
        self.assertNotIn("$RUNNER_TEMP/ci-venv",s)
