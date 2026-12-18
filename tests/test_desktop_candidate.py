import json,sys,tempfile,unittest,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"packaging"))
from desktop_candidate import build,sha,hook_config
class DesktopCandidateTests(unittest.TestCase):
    def test_openai_private_hooks_opt_in(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);archive=root/"source.zip";binary=root/"launcher"
            manifest={"name":"equity-research","version":"0.99.18","description":"Research only"}
            with zipfile.ZipFile(archive,"w") as z:
                z.writestr("equity-research/plugin.json",json.dumps(manifest))
                z.writestr("equity-research/.codex-plugin/plugin.json",json.dumps(dict(manifest,onboardingSkill="./skills/equity-research-setup/SKILL.md")))
                z.writestr("equity-research/skills/equity-research-setup/SKILL.md","# setup")
            binary.write_bytes(b"test fixture, not executable")
            args=(archive,sha(archive.read_bytes()),binary,sha(binary.read_bytes()),"darwin-arm64","openai")
            row=build(*args,root/"no-hooks")
            self.assertFalse(row["hooks_registered"])
            mcp=json.loads((root/"no-hooks/plugins/equity-research/mcp.json").read_text())
            self.assertEqual(mcp["mcpServers"]["equity-research"]["args"],["serve"])
            row=build(*args,root/"hooks",True)
            self.assertTrue(row["hooks_registered"])
            hook=json.loads((root/"hooks/plugins/equity-research/hooks/hooks.json").read_text())
            self.assertIn("SessionStart",hook["hooks"])
            self.assertEqual(row["host_acceptance"],"not_established")
            with self.assertRaises(ValueError):build(archive,"0"*64,*args[2:],root/"bad")
            self.assertFalse((root/"bad").exists())

    def test_copilot_hook_platforms(self):
        for target,key in (("windows-amd64","powershell"),("darwin-arm64","bash")):
            path,row=hook_config("copilot",target)
            self.assertEqual(path,"com.github.copilot/hooks/hooks.json")
            self.assertIn(key,row["hooks"]["sessionStart"][0])
            self.assertNotIn("apply",row["hooks"]["sessionStart"][0][key])
