import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import runtime_profile as runtime

class RuntimeProfileTests(unittest.TestCase):
    def test_profiles(self):
        with patch.object(runtime.sys,"version_info",(3,12,0)):
            self.assertEqual(runtime.doctor(importer=lambda _:None)["profile"],"dev")
            def importer(name):
                if name=="hypothesis":
                    raise ImportError(name)
            self.assertEqual(runtime.doctor(importer=importer)["profile"],"full")
            def missing(name):
                raise ImportError(name)
            self.assertEqual(runtime.doctor(importer=missing)["profile"],"skills_only")
        with patch.object(runtime.sys,"version_info",(3,13,0)):
            self.assertEqual(runtime.doctor(importer=lambda _:None)["profile"],"skills_only")
    def test_setup_requires_approval_and_fresh_path(self):
        with tempfile.TemporaryDirectory() as temp:
            with patch.object(runtime.sys,"version_info",(3,12,0)), patch.object(runtime.venv.EnvBuilder,"create") as create:
                with self.assertRaises(ValueError):
                    runtime.install("full",Path(temp)/"new")
                with self.assertRaises(ValueError):
                    runtime.install("full",temp,True)
                create.assert_not_called()

    def test_default_profile_uses_reviewed_constraints(self):
        with tempfile.TemporaryDirectory() as temp:
            with patch.object(runtime.sys,"version_info",(3,12,0)), patch.object(runtime.venv.EnvBuilder,"create"), patch.object(runtime.subprocess,"run") as run:
                runtime.install("full",Path(temp)/"new",True)
                argv=run.call_args_list[0].args[0]
                self.assertIn(str(runtime.ROOT/"constraints/runtime-3.12.txt"),argv)
                self.assertIn("--only-binary=:all:",argv)
                runtime.install("dev",Path(temp)/"dev",True)
                self.assertIn(str(runtime.ROOT/"constraints/ci-3.12.txt"),run.call_args_list[3].args[0])
