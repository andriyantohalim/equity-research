import subprocess,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from audit_repository import inventory
class GovernanceTests(unittest.TestCase):
    def test_branch_divergence_does_not_modify_refs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            def git(*args):return subprocess.check_output(["git","-C",tmp,*args],text=True).strip()
            git("init","-q","-b","main");git("config","user.name","Fixture");git("config","user.email","fixture@example.invalid")
            (root/"file").write_text("one");git("add",".");git("commit","-qm","one")
            git("checkout","-qb","milestone")
            (root/"file").write_text("two");git("commit","-qam","two")
            before=git("show-ref");result=inventory(root)
            row=next(x for x in result["branches"] if x["ref"]=="refs/heads/milestone")
            self.assertEqual((row["ahead"],row["behind"]),(1,0));self.assertFalse(row["merged_into_base"])
            self.assertEqual(row["disposition"],"review_only");self.assertEqual(git("show-ref"),before)
