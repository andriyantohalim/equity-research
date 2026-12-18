import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class StagingWorkflowTests(unittest.TestCase):
    def test_manual_read_only_staging(self):
        s=(ROOT/".github/workflows/release-staging.yml").read_text()
        for value in ("workflow_dispatch:","github.ref == 'refs/heads/main'","environment: release-staging","contents: read","persist-credentials: false","reproduce_package.py","release_gate.py prepare","origin/main"):
            self.assertIn(value,s)
        for value in ("pull_request:","push:","contents: write","gh release","git push","prepare_distribution.py"):
            self.assertNotIn(value,s)
