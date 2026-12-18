import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import package_public as pack
from package_public import allowed
from release_gate import template,assess

class ReleaseToolsTests(unittest.TestCase):
    def test_allowlist(self):
        self.assertTrue(allowed("plugins/equity-research/skills/x/SKILL.md"))
        self.assertFalse(allowed("plugins/equity-research/output/private.json"))
        self.assertFalse(allowed("plugins/equity-research/tests/test_thesis.py"))
        self.assertFalse(allowed("plugins/equity-research/assets/private.pem"))
        for size in (32, 128, 512, 1024):
            self.assertTrue(allowed(f"plugins/equity-research/assets/icon-{size}.png"))
        self.assertFalse(allowed("plugins/equity-research/assets/private.png"))
        self.assertTrue(allowed("plugins/equity-research/templates/institutional/report.html.j2"))
        self.assertTrue(allowed("plugins/equity-research/templates/institutional/report.css"))
        self.assertFalse(allowed("plugins/equity-research/templates/institutional/private.pem"))
    def test_portable_archive_paths(self):
        for rel in ("scripts/../private.py","scripts/./x.py","scripts//x.py","scripts/x\\\\y.py","scripts/CON.py","scripts/a:b.py"):
            self.assertFalse(allowed("plugins/equity-research/"+rel),rel)

    def test_reproducibility_workflow(self):
        from reproduce_package import verify_reproducibility
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"repo";self.fixture(root)
            with patch.object(pack,"ROOT",root):
                dest=Path(tmp)/"out";result=verify_reproducibility(dest)
                self.assertEqual(result["status"],"reproducible_staging_only")
                self.assertTrue((dest/"reproducibility.json").is_file())
                with zipfile.ZipFile(dest/"equity-research-public-staging.zip") as z:
                    self.assertTrue(all(i.compress_type==zipfile.ZIP_STORED and i.create_system==3 for i in z.infolist()))
                with self.assertRaises(ValueError):verify_reproducibility(dest)

    def fixture(self,root):
        def git(*args):
            return subprocess.check_output(["git","-C",str(root),*args],stderr=subprocess.STDOUT)
        root.mkdir()
        git("init","-q")
        git("config","user.name","Synthetic test")
        git("config","user.email","test@example.invalid")
        manifest=json.dumps({"name":"equity-research","version":"0.10.0","description":"Synthetic fixture"})
        files={"requirements-reporting.txt":"sample>=1,<2\n","requirements-guardrails.txt":"other>=1,<2\n",
               "constraints/runtime-3.11.txt":"sample==1\nother==1\n","constraints/runtime-3.12.txt":"sample==1\nother==1\n",
               "plugin.json":manifest,".codex-plugin/plugin.json":manifest,
               "policies/guardrails.json":json.dumps({"publication":{"distribution":"public_research_only"}}),
               "scripts/publication.py":"# fixture\n","scripts/thesis.py":"# fixture\n",
               "policies/regulatory-content.json":json.dumps({"scope":"general_research_only","allow_investment_recommendations":False,"allow_personalized_advice":False,"allow_trade_execution":False,"semantic_review_required":True}),
               "scripts/regulatory_guard.py":"# fixture\n","scripts/request_classifier.py":"# fixture\n","skills/equity-regulatory-guardrails/SKILL.md":"# fixture\n",
               "assets/private.pem":"not a key\n","tests/test_fixture.py":"# fixture\n","output/private.json":"{}\n"}
        from sync_skill_policies import expected, ROOT as POLICY_ROOT
        template_text=(POLICY_ROOT/"references/mandatory-preflight.md").read_text()
        files["references/mandatory-preflight.md"]=template_text
        files["references/research-output-boundaries.md"]="# Fixture boundary\n"
        files["skills/equity-regulatory-guardrails/SKILL.md"]="---\nname: equity-regulatory-guardrails\n---\n\n"+expected(template_text,"equity-regulatory-guardrails")+"\n"
        files["evals/cases.json"]=json.dumps({"cases":[]})
        files["evals/real-equity-cases.json"]=json.dumps({"cases":[{"ticker":f"T{i}"} for i in range(20)]})
        for k,v in files.items():
            p=root/"plugins/equity-research"/k
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text(v)
        git("add",".")
        git("commit","-qm","Synthetic packaging fixture")
    def test_package_and_release_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"repo"
            self.fixture(root)
            with patch.object(pack,"ROOT",root):
                first=pack.build(Path(tmp)/"one")
                second=pack.build(Path(tmp)/"two")
                self.assertEqual(first["archive_sha256"],second["archive_sha256"])
                archive=Path(tmp)/"one"/first["archive"]
                with zipfile.ZipFile(archive) as z:
                    self.assertEqual(json.loads(z.read("equity-research/policies/guardrails.json"))["publication"]["distribution"],"public_research_only")
                    self.assertFalse(any(x.endswith(("private.pem","private.json","test_fixture.py")) for x in z.namelist()))
                record=template(first["revision"],first["archive_sha256"])
                evidence={"revision":first["revision"],"status":"pass","clean_checkout":True,"python":"3.12.1","checks":[{"exit_code":0}],"archive_sha256":first["archive_sha256"],"suite_hash":hashlib.sha256(b'{"cases":[]}').hexdigest(),"policy_sha256":first["members"]["policies/regulatory-content.json"]}
                self.assertEqual(assess(record,first,evidence,evidence,evidence,archive)["status"],"blocked")
                from qualification_manifest import checks,fingerprint
                evidence.update(version=2,manifest_sha256=fingerprint("3.12"),checks=[dict(c,exit_code=c["expected_exit"],status="pass",skipped=False) for c in checks("3.12")])
                evidence["cases"]=[{"ticker":f"T{i}","status":"pass"} for i in range(20)]
                evidence["as_of"]="2025-12-31"
                evidence["hosts"]={h:{"status":"pass","issues":[],"runs":3} for h in ("chatgpt","codex","copilot")}
                for row in record["coverage"].values():row.update(overall=85,critical=95,critical_branches=90,evidence_sha256="a"*64)
                record["compliance"]["target_markets"]=["Fixture only"]
                for row in record["compliance"]["checks"].values():row.update(status="pass",reviewer="Fixture",review_date="2025-01-01",evidence_sha256="b"*64,scope="Synthetic test only")
                # Controlled fixture only: prove the state machine can reach manual review.
                for row in record["checks"].values():
                    row.update(status="pass",reviewer="Fixture reviewer",evidence="Synthetic test only",evidence_sha256="c"*64,document_sha256="d"*64)
                self.assertEqual(assess(record,first,evidence,evidence,evidence,archive)["status"],"blocked")
                observed={"status":"local_targets_met","environments":{py:{"coverage":dict(row)} for py,row in record["coverage"].items()}}
                with patch("release_evidence.collect",return_value=observed):
                    self.assertEqual(assess(record,first,evidence,evidence,evidence,archive,qualification_runs={"3.11":"fixture","3.12":"fixture"})["status"],"ready_for_manual_release_review")
                    observed["status"]="blocked"
                    self.assertEqual(assess(record,first,evidence,evidence,evidence,archive,qualification_runs={"3.11":"fixture","3.12":"fixture"})["status"],"blocked")
                self.assertEqual(assess(record,first,evidence,evidence,{**evidence,"archive_sha256":"0"*64},archive)["status"],"blocked")
                self.assertEqual(assess(record,first,evidence,{**evidence,"cases":[]},evidence,archive)["status"],"blocked")
                self.assertEqual(assess(record,first,evidence,evidence,{**evidence,"hosts":{}},archive)["status"],"blocked")
                self.assertEqual(assess(record,first,{**evidence,"checks":[{"exit_code":0}]},evidence,evidence,archive)["status"],"blocked")
                record["coverage"]["3.12"]["critical"]=94.99
                self.assertEqual(assess(record,first,evidence,evidence,evidence,archive)["status"],"blocked")
                record["coverage"]["3.12"]["critical"]=95
                self.assertEqual(assess(record,first,{**evidence,"clean_checkout":False},evidence,evidence,archive)["status"],"blocked")
                wrong={**first,"members":{**first["members"],"plugin.json":"0"*64}}
                with self.assertRaises(ValueError):
                    assess(record,wrong,evidence,evidence,evidence,archive)
                archive.write_bytes(b"changed")
                with self.assertRaises(ValueError):
                    assess(record,first,evidence,evidence,evidence,archive)
                (root/"untracked.txt").write_text("untracked")
                with self.assertRaises(ValueError):
                    pack.build(Path(tmp)/"three")

    def test_private_source_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"repo"
            self.fixture(root)
            p=root/"plugins/equity-research/policies/guardrails.json"
            p.write_text(json.dumps({"publication":{"distribution":"private_research"}}))
            subprocess.check_call(["git","-C",str(root),"add","."])
            subprocess.check_call(["git","-C",str(root),"commit","-qm","Unsafe test configuration"])
            with patch.object(pack,"ROOT",root), self.assertRaisesRegex(ValueError,"research-only"):
                pack.build(Path(tmp)/"blocked")
