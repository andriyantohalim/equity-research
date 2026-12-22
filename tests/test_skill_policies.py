import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from sync_skill_policies import ROOT, check_members, sync

class SkillPolicyTests(unittest.TestCase):
    def test_installed(self):
        sync()
    def test_windows_line_endings_are_accepted(self):
        # A CRLF checkout (Windows default core.autocrlf=true) carries the same
        # content; only the line endings differ, so the check must still pass.
        files={p.relative_to(ROOT).as_posix():p.read_bytes() for p in ROOT.glob("skills/*/SKILL.md")}
        for k in ("references/mandatory-preflight.md","references/research-output-boundaries.md","policies/regulatory-content.json"):
            files[k]=(ROOT/k).read_bytes()
        crlf={k:v.replace(b"\r\n",b"\n").replace(b"\n",b"\r\n") for k,v in files.items()}
        self.assertTrue(all(b"\r\n" in v for v in crlf.values()))
        check_members(crlf)
    def test_missing_and_modified(self):
        files={p.relative_to(ROOT).as_posix():p.read_bytes() for p in ROOT.glob("skills/*/SKILL.md")}
        for k in ("references/mandatory-preflight.md","references/research-output-boundaries.md","policies/regulatory-content.json"):
            files[k]=(ROOT/k).read_bytes()
        check_members(files)
        target="skills/technical-analysis/SKILL.md"
        original=files[target]
        files[target]=original.replace(b"before execution",b"after execution")
        with self.assertRaises(ValueError):
            check_members(files)
        files[target]=original
        del files["references/research-output-boundaries.md"]
        with self.assertRaises(ValueError):
            check_members(files)
