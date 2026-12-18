"""Real isolated interpreter coverage regression (requires pinned developer tooling)."""
import importlib.util,json,os,subprocess,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from coverage_configuration import configure
class SubprocessCoverageTests(unittest.TestCase):
    def test_isolated_child_is_measured(self):
        if importlib.util.find_spec("coverage") is None:self.skipTest("Coverage developer dependency required")
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"source";source.mkdir()
            (source/"child.py").write_text("x = 1\nif x:\n    print(x)\n",encoding="utf-8")
            driver=root/"driver.py"
            driver.write_text("import subprocess,sys\nsubprocess.run([sys.executable,'-I',"+repr(str(source/"child.py"))+"],check=True)\n",encoding="utf-8")
            cfg=configure(root,source)
            env={k:v for k,v in os.environ.items() if "COVERAGE" not in k}
            env.update(COVERAGE_RCFILE=str(cfg),COVERAGE_FILE=str(root/".coverage"))
            for args in (["run",str(driver)],["combine",str(root)],["json","-o",str(root/"coverage.json")]):
                p=subprocess.run([sys.executable,"-m","coverage",*args],cwd=root,env=env,capture_output=True,text=True,timeout=60)
                self.assertEqual(p.returncode,0,p.stdout+p.stderr)
            data=json.loads((root/"coverage.json").read_text())
            child=next(v for k,v in data["files"].items() if k.endswith("child.py"))
            self.assertEqual(child["summary"]["covered_lines"],3)
            self.assertTrue(data["meta"]["branch_coverage"])
