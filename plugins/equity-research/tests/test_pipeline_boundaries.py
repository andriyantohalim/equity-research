"""Offline subprocess integration tests; no host or live evidence claims."""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from research import read, write
from schema_migration import migrate
from schema_validator import validate_contract

OUTPUTS = {"validation.json", "fundamentals.json", "technical.json", "valuation.json",
           "valuation-metrics.json", "dividends.json", "financial-health.json",
           "quantitative.json", "competitive.json", "advanced-analysis.json"}


def invoke(script, *args):
    env = dict(os.environ, MPLBACKEND="Agg")
    env.pop("EQUITY_RESEARCH_REVIEW_PUBLIC_KEY", None)
    return subprocess.run([sys.executable, str(ROOT / "scripts" / script), *map(str, args)],
                          text=True, capture_output=True, env=env, timeout=120)


class PipelineBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.input = self.root / "input.json"
        self.snapshot = migrate(read(ROOT / "examples/synthetic.json"))
        write(self.input, self.snapshot)

    def run_research(self, command, out, *extra):
        return invoke("research.py", command, "--input", self.input, "--out", out, *extra)

    def test_complete_output_inventory_and_reproducible_data(self):
        results = []
        for name in ("first", "second"):
            out = self.root / name
            process = self.run_research("run", out)
            self.assertEqual(process.returncode, 0, process.stderr)
            self.assertEqual({p.name for p in out.glob("*.json")}, OUTPUTS)
            result = {}
            for filename in OUTPUTS - {"validation.json"}:
                envelope = read(out / filename)
                self.assertEqual(validate_contract("common/skill-result.schema.json", envelope), [],
                                 filename)
                result[filename] = envelope["data"]
            results.append(result)
        self.assertEqual(results[0], results[1])

    def test_invalid_input_cannot_create_analysis_or_report(self):
        self.snapshot["prices"][0]["source_id"] = "nonexistent-synthetic-source"
        write(self.input, self.snapshot)
        validation = self.root / "validation.json"
        self.assertEqual(self.run_research("validate", validation).returncode, 2)
        self.assertEqual(read(validation)["status"], "blocked")
        for command in ("run", "fundamentals", "technical", "valuation", "valuation-metrics",
                        "dividends", "competitive", "financial-health", "advanced-analysis",
                        "report", "charts"):
            with self.subTest(command=command):
                out = self.root / ("blocked-" + command)
                extra = ("--formats", "html") if command == "report" else ()
                self.assertEqual(self.run_research(command, out, *extra).returncode, 2)
                self.assertFalse(out.exists())

    def test_malformed_json_and_input_overwrite_are_rejected(self):
        before = self.input.read_bytes()
        self.assertEqual(self.run_research("validate", self.input).returncode, 2)
        self.assertEqual(self.input.read_bytes(), before)
        for i, malformed in enumerate(("{", '{"value":1e999}')):
            self.input.write_text(malformed, encoding="utf-8")
            out = self.root / ("malformed-" + str(i))
            self.assertEqual(self.run_research("run", out).returncode, 2)
            self.assertFalse(out.exists())

    def test_report_refuses_nonempty_output_directory(self):
        out = self.root / "existing"
        out.mkdir()
        sentinel = out / "research.html"
        sentinel.write_bytes(b"existing synthetic report")
        before = hashlib.sha256(sentinel.read_bytes()).hexdigest()
        self.assertEqual(self.run_research("report", out, "--formats", "html").returncode, 2)
        self.assertEqual(hashlib.sha256(sentinel.read_bytes()).hexdigest(), before)
        self.assertEqual(list(out.iterdir()), [sentinel])

    def test_workflow_cli_blocks_unreviewed_and_tampered_ledger(self):
        ledger = self.root / "ledger.json"
        plan = invoke("workflow.py", "plan", "--snapshot", self.input, "--out", ledger)
        self.assertEqual(plan.returncode, 0, plan.stderr)
        original = ledger.read_bytes()
        for name in ("unreviewed", "tampered"):
            if name == "tampered":
                value = json.loads(original)
                value["stages"] = []
                write(ledger, value)
            out = self.root / (name + ".json")
            decision = invoke("workflow.py", "check", "--snapshot", self.input,
                              "--ledger", ledger, "--out", out)
            self.assertEqual(decision.returncode, 2, decision.stderr)
            if out.exists():
                result = read(out)
                self.assertEqual(result["status"], "blocked")
                self.assertEqual(result["rating"], "NO_RATING")
            else:
                self.assertEqual(name, "tampered", "Unreviewed case must produce a decision")
        before = ledger.read_bytes()
        self.assertEqual(invoke("workflow.py", "check", "--snapshot", self.input,
                                "--ledger", ledger, "--out", ledger).returncode, 2)
        self.assertEqual(ledger.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
