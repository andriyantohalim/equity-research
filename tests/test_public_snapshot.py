"""History scan and single-commit public snapshot export."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from history_scan import scan
from export_public_snapshot import export

PLUGIN = json.dumps({"name": "equity-research", "version": "1.2.3"})
# Sample credentials are assembled at runtime so this repository's own history stays clean.
SAMPLE_OPENAI = "sk-" + "abcdefghijklmnopqrstuvwx12345"
SAMPLE_AWS = "AKIA" + "ABCDEFGHIJKLMNOP"


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=True).stdout.strip()


def fixture(root, commits):
    root.mkdir(parents=True, exist_ok=True)
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.name", "Fixture")
    git(root, "config", "user.email", "fixture@example.invalid")
    for files in commits:
        for name, body in files.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body, encoding="utf-8")
        git(root, "add", "-A")
        git(root, "commit", "-qm", "fixture")


class HistoryScanTests(unittest.TestCase):
    def test_clean_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            fixture(repo, [{"README.md": "hello\n"}, {"README.md": "hello world\n"}])
            report = scan(repo)
            self.assertEqual(report["status"], "clean")
            self.assertEqual(report["commits"], 2)

    def test_secret_in_history_is_found_after_removal(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            fixture(repo, [{"notes.txt": "key " + SAMPLE_OPENAI + "\n"}, {"notes.txt": "clean\n"}])
            report = scan(repo)
            self.assertEqual(report["status"], "findings")
            self.assertTrue(any(f["pattern"] == "openai_key" for f in report["secret_findings"]))

    def test_placeholder_values_are_not_findings(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            fixture(repo, [{"a.py": 'provider("a", token="synthetic")\n'}])
            self.assertEqual(scan(repo)["status"], "clean")


class SnapshotExportTests(unittest.TestCase):
    def repo(self, tmp, extra=None):
        root = Path(tmp) / "repo"
        fixture(root, [
            {"plugins/equity-research/plugin.json": PLUGIN, "README.md": "first\n"},
            {"README.md": "second\n", **(extra or {})},
        ])
        return root

    def test_snapshot_is_one_commit_without_source_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = self.repo(tmp)
            out = Path(tmp) / "public"
            manifest = export(out, root=repo)
            self.assertEqual(git(out, "rev-list", "--count", "HEAD"), "1")
            self.assertNotIn("parent", git(out, "cat-file", "-p", "HEAD"))
            self.assertEqual(git(out, "rev-parse", "HEAD"), manifest["snapshot_commit"])
            self.assertEqual(manifest["source_revision"], git(repo, "rev-parse", "HEAD"))
            self.assertEqual(manifest["plugin_version"], "1.2.3")
            self.assertEqual((out / "README.md").read_text(encoding="utf-8"), "second\n")
            self.assertEqual(manifest["members"]["README.md"], hashlib.sha256(b"second\n").hexdigest())
            self.assertTrue((Path(tmp) / "public.manifest.json").is_file())

    def test_export_refuses_history_with_findings(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = self.repo(tmp, {"leak.txt": SAMPLE_AWS + "\n"})
            with self.assertRaises(ValueError):
                export(Path(tmp) / "public", root=repo)

    def test_export_refuses_target_inside_repo_or_non_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = self.repo(tmp)
            with self.assertRaises(ValueError):
                export(repo / "public", root=repo)
            existing = Path(tmp) / "existing"
            existing.mkdir()
            (existing / "keep.txt").write_text("x", encoding="utf-8")
            with self.assertRaises(ValueError):
                export(existing, root=repo)

    def test_author_override_is_used_for_the_snapshot_commit(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = self.repo(tmp)
            out = Path(tmp) / "public"
            export(out, root=repo, author_name="Public Person", author_email="noreply@example.invalid")
            self.assertEqual(git(out, "log", "-1", "--format=%an <%ae>"), "Public Person <noreply@example.invalid>")


if __name__ == "__main__":
    unittest.main()
