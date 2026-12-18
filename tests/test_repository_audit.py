import sys
import subprocess
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from audit_repository import inventory

class RepositoryAuditTests(unittest.TestCase):
    def test_read_only_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            def git(*args):
                return subprocess.check_output(["git","-C",tmp,*args],text=True).strip()
            git("init","-q","-b","main")
            git("config","user.name","Fixture")
            git("config","user.email","fixture@example.invalid")
            (root/"file").write_text("fixture")
            git("add",".")
            git("commit","-qm","fixture")
            git("branch","merged")
            git("tag","fixture")
            before=git("show-ref")
            (root/"dirty").write_text("untracked")
            result=inventory(root)
            self.assertFalse(result["checkout_clean"])
            self.assertTrue(result["worktrees"][0]["dirty"])
            self.assertFalse(result["license_file_present"])
            self.assertIn("fixture",result["tags"])
            self.assertTrue(all(x["merged_into_base"] for x in result["branches"]))
            self.assertEqual(git("show-ref"),before)
            self.assertNotIn(tmp,str(result))
