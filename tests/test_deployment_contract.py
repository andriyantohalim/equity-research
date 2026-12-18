import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class DeploymentTests(unittest.TestCase):
    def test_container_defaults(self):
        docker=(ROOT/"deployment/Dockerfile").read_text()
        compose=(ROOT/"deployment/compose.yaml").read_text()
        for text in ("USER 10001:10001","pip check","runtime-3.12.txt","requirements-mcp.txt"):
            self.assertIn(text,docker)
        for text in ("read_only: true","cap_drop: [ALL]","network_mode: none","pids_limit:"):
            self.assertIn(text,compose)
        self.assertNotIn("ports:",compose)
        self.assertNotIn("privileged: true",compose)
