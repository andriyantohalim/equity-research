import json,sys,tempfile,unittest,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from installation_diagnostics import diagnose

def probe(root):
    return dict(supported_python=True,python="3.12.1",profile="full",groups={})

class InstallationTests(unittest.TestCase):
    def test_installed_package_and_version(self):
        r=diagnose(ROOT,probe=probe)
        self.assertEqual(r["status"],"local_checks_pass",r)
        self.assertEqual(r["skill_count"],50)
        self.assertNotIn(str(ROOT),json.dumps(r))
        self.assertEqual(diagnose(ROOT,probe=probe,expected_version="0.0.0")["status"],"blocked")
    def test_missing_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            r=diagnose(tmp,probe=probe)
            self.assertEqual(r["status"],"blocked")
            self.assertIn("plugin.json",r["missing_members"])
            self.assertNotIn(tmp,json.dumps(r))
    def test_limited_runtime(self):
        r=diagnose(ROOT,probe=lambda root:dict(probe(root),profile="skills_only"))
        self.assertEqual(r["status"],"limited")

    def test_malformed_package_metadata_is_safe(self):
        from installation_diagnostics import REQUIRED
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for name in REQUIRED:
                target=root/name
                target.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(ROOT/name,target)
            (root/"policies/regulatory-content.json").write_text("[]")
            self.assertEqual(diagnose(root,probe=probe)["status"],"blocked")
            (root/"plugin.json").write_text('{"version":"unexpected sensitive text","name":"equity-research"}')
            result=diagnose(root,probe=probe)
            self.assertIsNone(result["package_version"])
            self.assertNotIn("unexpected sensitive text",json.dumps(result))
