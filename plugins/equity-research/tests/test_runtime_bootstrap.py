import sys,tempfile,unittest
from pathlib import Path
from unittest.mock import Mock
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from runtime_bootstrap import candidates,select
class BootstrapTests(unittest.TestCase):
    def test_old_python_is_not_terminal(self):
        probe=Mock(side_effect=[{"status":"unsupported"},{"status":"supported","profile":"skills_only"},{"status":"supported","profile":"full"}])
        qualify=Mock(return_value={"status":"ready"})
        chosen,supported,r=select(["old","missing","ready"],probe=probe,qualify=qualify)
        self.assertEqual(chosen,"ready");self.assertEqual(supported,["missing","ready"])
        qualify.assert_called_once_with("ready",False)
        self.assertEqual(len(r["attempts"]),3)
    def test_failed_execution_not_a_ready_runtime(self):
        probe=Mock(return_value={"status":"supported","profile":"full"})
        chosen,_,r=select(["one","two"],probe=probe,qualify=Mock(return_value={"status":"blocked"}))
        self.assertIsNone(chosen);self.assertEqual(r["status"],"blocked")
    def test_path_opt_in(self):
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/"python3.12";f.touch();f.chmod(0o700)
            env={"PATH":tmp}
            self.assertNotIn(str(f),candidates(environ=env,platform="other"))
            self.assertIn(str(f),candidates(trust_path=True,environ=env,platform="other"))
            with self.assertRaises(ValueError):candidates(["relative/python"])
