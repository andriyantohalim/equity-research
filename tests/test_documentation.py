import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import sync_documentation as docs

class DocumentationTests(unittest.TestCase):
    def test_current(self):
        docs.sync()
    def test_drift(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            for name in docs.DOCS:
                path=root/name
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_text(docs.START+"\nstale\n"+docs.END,encoding="utf-8")
            with patch.object(docs,"metadata",return_value=docs.START+"\nnew\n"+docs.END):
                with self.assertRaises(ValueError):
                    docs.sync(root)
                docs.sync(root,write=True)
                docs.sync(root)

    def test_installation_guide_routes(self):
        root = Path(__file__).resolve().parents[1]
        guide = (root / "docs/installation.md").read_text(encoding="utf-8")
        readme = (root / "README.md").read_text(encoding="utf-8")
        for anchor, heading in (
            ("a1-chatgpt-desktop-without-cli", "A1. ChatGPT desktop without CLI"),
            ("a2-chatgpt-desktop-with-cli", "A2. ChatGPT desktop with CLI"),
            ("b1-github-copilot-desktop-without-cli", "B1. GitHub Copilot desktop without CLI"),
            ("b2-github-copilot-desktop-with-cli", "B2. GitHub Copilot desktop with CLI"),
        ):
            self.assertIn("## " + heading, guide)
            self.assertIn("docs/installation.md#" + anchor, readme)
        for filename in ("docs/quickstart.md", "tests/smoke-test.md"):
            self.assertIn("installation.md", (root / filename).read_text(encoding="utf-8"))
        for literal in (
            "Code > Download ZIP",
            "codex plugin marketplace add andriyantohalim/equity-research --ref main",
            "copilot plugin marketplace add andriyantohalim/equity-research",
            "copilot plugin install equity-research@equity-research",
            "copilot plugin install andriyantohalim/equity-research:plugins/equity-research",
            "EQUITY_RESEARCH_PLUGIN_READY",
            "doctor --require full",
            "BLOCKED",
        ):
            self.assertIn(literal, guide)
        self.assertNotIn("codex plugin marketplace add andriyantohalim/equity-research", readme)
        self.assertNotIn("copilot plugin marketplace add andriyantohalim/equity-research", readme)
