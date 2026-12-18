"""The branch-cleanup record must stay in the repository and stay complete."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "docs" / "branch-prune-2026-12-18.md"
ROW = re.compile(r"^\| `([^`]+)` \| (\d{4}-\d{2}-\d{2}) \| `([0-9a-f]{40})` \|", re.M)


class BranchCleanupRecordTests(unittest.TestCase):
    def test_record_is_linked_from_governance(self):
        self.assertTrue(RECORD.is_file())
        governance = (ROOT / "docs" / "repository-governance.md").read_text(encoding="utf-8")
        self.assertIn("branch-prune-2026-12-18.md", governance)

    def test_every_pruned_unmerged_branch_has_a_recoverable_tip(self):
        rows = ROW.findall(RECORD.read_text(encoding="utf-8"))
        self.assertEqual(46, len(rows), "update the record if the cleanup scope changes")
        self.assertEqual(46, len({sha for _, _, sha in rows}), "tip SHAs must be unique")


if __name__ == "__main__":
    unittest.main()
