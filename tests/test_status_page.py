"""The status page must stay reachable from the README and keep its links valid."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATUS = ROOT / "docs" / "status.md"
LINK = re.compile(r"\]\(([^)]+)\)")


class StatusPageTests(unittest.TestCase):
    def test_readme_points_at_the_status_page(self):
        self.assertTrue(STATUS.is_file())
        self.assertIn("docs/status.md", (ROOT / "README.md").read_text(encoding="utf-8"))

    def test_local_links_resolve(self):
        text = STATUS.read_text(encoding="utf-8")
        targets = [t for t in LINK.findall(text) if not t.startswith(("http://", "https://", "mailto:", "#"))]
        self.assertTrue(targets, "status page should link to its evidence")
        for target in targets:
            path = (STATUS.parent / target.split("#")[0]).resolve()
            self.assertTrue(path.exists(), f"broken status link: {target}")

    def test_status_page_states_the_blocked_areas(self):
        text = STATUS.read_text(encoding="utf-8").lower()
        for topic in ("installed-host acceptance", "not verified", "next gate", "branch protection"):
            self.assertIn(topic, text)


if __name__ == "__main__":
    unittest.main()
