import sys,tempfile,subprocess,unittest
from pathlib import Path
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from capability_gate import configure as research_configure
from scoped_report import scope_for
from research import read
from runtime_profile import doctor
from qualified_report import produce
from debug_archive import verify
from debug_cross_host import assess
class DebugE2ETests(unittest.TestCase):
    def test_cross_host_local_archives_and_issue_drafts(self):
        cli=[sys.executable,str(ROOT/"scripts/debug_cli.py")]
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);archives=[]
            def run(*args):
                p=subprocess.run(cli+list(map(str,args)),capture_output=True,text=True,timeout=120)
                self.assertEqual(p.returncode,0,p.stderr+p.stdout)
                return p
            for host in ("chatgpt","codex","copilot"):
                c=root/(host+"-config.json");d=root/(host+"-record.json");z=root/(host+".zip")
                run("configure","--mode","both","--host",host,"--scope","host_only","--out",c)
                run("collect","--config",c,"--out",d)
                run("archive","--record",d,"--out",z)
                run("verify-archive","--archive",z);archives.append(z)
                result=read(d)
                self.assertEqual(result["host_acceptance"],"not_established")
                self.assertTrue(all(r["status"]=="unknown" for r in result["host_stages"].values()))
            out=root/"cross.json"
            run("compare-hosts",*[a for path in archives for a in ("--archive",path)],"--out",out)
            self.assertEqual(read(out)["status"],"recorded_comparison_candidate")
            self.assertEqual(read(out)["host_acceptance"],"not_established")
            with self.assertRaises(ValueError):assess([archives[0]]*3)
            issues=root/"issues.json"
            run("draft-issues","--record",d,"--out",issues)
            self.assertTrue(read(issues)["approval_required"])
            self.assertEqual(read(issues)["submission"],"not_sent")
    def test_actual_qualified_report_then_tampered_artifact(self):
        if doctor()["profile"] not in ("full","dev"):self.skipTest("Full runtime required")
        from debug_cli import collect
        from debug_config import configure
        from debug_archive import export
        source=ROOT/"examples/synthetic.json"
        request=research_configure("standard_research",["fundamentals"],scope_for(read(source),"pdf"))
        config=configure("both","copilot","report",fmt="pdf")
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);out=root/"report"
            result=produce(source,out,request,fmt="pdf")
            self.assertEqual(result["status"],"completed")
            data=collect(config,source=source,directory=out,request=request)
            checks={r["check"]:r["status"] for r in data["local_checks"]}
            self.assertEqual(checks["report_binding"],"pass")
            self.assertEqual(checks["quality"],"partial")
            self.assertEqual(checks["visual"],"partial")
            self.assertEqual(data["scorecard"]["status"],"incomplete")
            z=root/"qa.zip";export(data,z)
            self.assertEqual(verify(z)["status"],"hashes_match")
            with ZipFile(z) as archive:
                text=b"".join(archive.read(n) for n in archive.namelist())
                self.assertNotIn(b"Synthetic Example Corporation",text)
                self.assertNotIn(str(root).encode(),text)
                self.assertNotIn(b"example.com",text)
            with (out/"research.pdf").open("ab") as f:f.write(b"modified")
            bad=collect(config,source=source,directory=out,request=request)
            self.assertEqual({r["check"]:r["status"] for r in bad["local_checks"]}["report_binding"],"fail")
            self.assertIn("report_binding_failed",{d["code"] for d in bad["defects"]})
