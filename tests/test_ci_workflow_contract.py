"""Textual guards for the hosted workflow; not workflow execution or host acceptance."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "equity-research-checks.yml"
GUIDE = ROOT / "docs" / "github-actions.md"


class CIWorkflowContractTests(unittest.TestCase):
    def setUp(self):
        self.text = WORKFLOW.read_text(encoding="utf-8")

    def test_required_gates_are_present(self):
        import sys
        sys.path.insert(0,str(ROOT/"scripts"))
        from qualification_manifest import checks
        ids={c["id"] for c in checks("3.12")}
        self.assertTrue({"structure","schemas","plugin_tests","coverage_gate","dependency_lock","performance","repository_tests","synthetic_run","plan","deny_publication","decision_check","restricted_check","report_reproduction"}<=ids)
        self.assertIn('python scripts/local_regression.py --out "$CI_WORK/qualification"',self.text)

    def test_fail_closed_assertions_survive(self):
        import sys
        sys.path.insert(0,str(ROOT/"scripts"))
        from qualification_manifest import checks
        from qualification_assertions import check
        self.assertEqual(next(c["expected_exit"] for c in checks("3.12") if c["id"]=="deny_publication"),2)
        self.assertTrue(check("decision",{"rating":"NO_RATING","status":"blocked"}))
        self.assertFalse(check("decision",{"rating":"NO_RATING","status":"pass"}))
        self.assertFalse(check("report",{"rating":"NO_RATING","artifacts":[] }))

    def test_gates_cannot_be_softened(self):
        self.assertNotIn("continue-on-error", self.text)
        self.assertNotIn("|| true", self.text)
        self.assertNotRegex(self.text, r"(?m)^\s+if:\s*false\s*$")

    def test_versions_and_triggers(self):
        self.assertIn("python: ['3.11', '3.12']", self.text)
        self.assertIn("pull_request:", self.text)
        self.assertIn("workflow_dispatch:", self.text)

    def test_action_pip_cache_stays_disabled_for_the_job_local_cache(self):
        # actions/setup-python saves ~/.cache/pip in its post step. The job keeps
        # pip's cache inside the disposable workspace, so enabling the action
        # cache leaves the folder missing and fails the hosted job after all
        # checks passed. See docs/github-actions.md.
        self.assertNotIn("cache: pip", self.text)
        self.assertNotIn("cache-dependency-path", self.text)
        self.assertIn('echo "XDG_CACHE_HOME=$work/cache" >> "$GITHUB_ENV"', self.text)

    def test_reused_runner_output_is_reset(self):
        self.assertIn("RUNNER_TEMP", self.text)
        self.assertNotIn("/tmp/guardrail", self.text)
        self.assertNotIn("/tmp/equity-research-test", self.text)
        self.assertIn('mktemp -d "$RUNNER_TEMP/equity-ci.XXXXXX"', self.text)
        self.assertIn('rm -rf -- "$CI_WORK"', self.text)

    def test_report_artifact_coverage(self):
        import sys
        sys.path.insert(0,str(ROOT/"scripts"))
        from qualification_manifest import checks
        plan={c["id"]:c["command"] for c in checks("3.12")}
        self.assertIn("dev",plan["runtime"])
        self.assertIn("docx,xlsx,pptx,pdf,html",plan["render"])
        self.assertIn("--directory",plan["reopen"])
        self.assertIn("MPLBACKEND: Agg", self.text)

    def test_runner_override_is_documented(self):
        self.assertIn("vars.CI_RUNNER", self.text)
        self.assertIn("docs/github-actions.md", self.text)
        guide = GUIDE.read_text(encoding="utf-8")
        self.assertIn("CI_RUNNER", guide)
        self.assertIn("billing", guide.lower())
        self.assertIn("python3.11", guide)
        self.assertIn(".env", guide)
        self.assertIn("(docs/github-actions.md)", (ROOT / "README.md").read_text(encoding="utf-8"))

    def test_self_hosted_jobs_skip_the_sudo_installer(self):
        self.assertIn("if: runner.environment != 'self-hosted'", self.text)
        self.assertIn("if: runner.environment == 'self-hosted'", self.text)
        self.assertIn('echo "PYTHON=$bin" >> "$GITHUB_ENV"', self.text)
        self.assertIn('"${PYTHON:-python}" -m venv "$work/venv"', self.text)


if __name__ == "__main__":
    unittest.main()
