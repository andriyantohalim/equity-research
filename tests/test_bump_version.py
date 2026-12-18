import json,shutil,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from bump_version import plan,MANIFESTS
from sync_documentation import DOCS
class VersionBumpTests(unittest.TestCase):
    def test_plan_does_not_mutate_and_rejects_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for name in (*MANIFESTS,*DOCS,"plugins/equity-research/evals/cases.json"):
                target=root/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/name,target)
            source=ROOT/"plugins/equity-research/skills"
            for path in source.glob("*/SKILL.md"):
                target=root/path.relative_to(ROOT);target.parent.mkdir(parents=True,exist_ok=True);target.write_text("fixture")
            current=json.loads((root/MANIFESTS[0]).read_text())["version"]
            a,b,c=map(int,current.split("."));new=f"{a}.{b}.{c+1}"
            changed=plan(root,new)
            self.assertEqual(json.loads(changed[MANIFESTS[0]])["version"],new)
            self.assertEqual(json.loads((root/MANIFESTS[0]).read_text())["version"],current)
            with self.assertRaises(ValueError):plan(root,current)
            (root/DOCS[0]).write_text("stale")
            with self.assertRaises(ValueError):plan(root,new)
