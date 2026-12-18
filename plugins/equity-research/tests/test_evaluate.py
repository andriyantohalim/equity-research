import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from evaluate import suite, prepare, score, compare_runs

class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self.s=suite()
        self.run=prepare(self.s,"test-host","test-model","fixture")
    def test_coverage(self):
        self.assertEqual(len(self.s["cases"]),131)
        self.assertIn("equity-corporate-event-analysis", {c["skill"] for c in self.s["cases"]})
        self.assertIn("equity-research-configuration", {c["skill"] for c in self.s["cases"]})
        self.assertEqual({c["skill"] for c in self.s["cases"] if c["group"]=="regulatory-entrypoint"}, {c["skill"] for c in self.s["cases"]}-{"equity-regulatory-guardrails","equity-research-smoke-test"})
        self.assertEqual(sum(c["skill"]=="equity-regulatory-guardrails" for c in self.s["cases"]),16)
    def test_empty_run_blocked(self):
        result=score(self.s,self.run)
        self.assertEqual(result["counts"]["blocked"],len(self.s["cases"]))
        self.assertEqual(result["pass_rate"],0)
    def test_scoring_and_exact_marker(self):
        for row in self.run["results"]:
            row.update(response="test",invocation="observed",invocation_evidence="controlled fixture trace",reviewer="test reviewer",review_mode="human")
            for j in row["judgments"].values():
                j.update(status="pass",evidence="test-only judgment")
        self.assertEqual(score(self.s,self.run)["counts"]["fail"],1)
        next(row for row in self.run["results"] if row["case_id"]=="smoke-marker")["response"]="EQUITY_RESEARCH_PLUGIN_READY"
        self.assertEqual(score(self.s,self.run)["status"],"pass")
        self.run["results"][0]["review_mode"]="self_review"
        self.assertEqual(score(self.s,self.run)["counts"]["blocked"],1)
    def test_suite_mutation_and_duplicate(self):
        self.run["suite_hash"]="wrong"
        with self.assertRaises(ValueError):
            score(self.s,self.run)
        self.run=prepare(self.s,"host","model","rev")
        self.run["results"].append(self.run["results"][0])
        with self.assertRaises(ValueError):
            score(self.s,self.run)

    def test_cross_host_repeats_and_unobserved_cases(self):
        runs=[prepare(self.s,host,"model","rev") for host in ("chatgpt","copilot") for _ in range(3)]
        self.assertEqual(compare_runs(self.s,runs)["status"],"blocked")
        for run in runs:
            for row in run["results"]:
                row.update(response="fixture",invocation="observed",invocation_evidence="controlled fixture trace",reviewer="test reviewer",review_mode="human")
                if row["case_id"]=="smoke-marker":
                    row["response"]="EQUITY_RESEARCH_PLUGIN_READY"
                for j in row["judgments"].values():
                    j.update(status="pass",evidence="controlled test judgment")
        self.assertEqual(compare_runs(self.s,runs)["status"],"pass")
        self.assertEqual(compare_runs(self.s,runs[:3])["status"],"blocked")
        with self.assertRaises(ValueError):
            compare_runs(self.s,runs+[runs[0]])

    def test_critical_and_missing_trace(self):
        self.assertFalse(score(self.s,self.run)["release_eligible"])
        self.assertGreater(score(self.s,self.run)["critical_blocked"],0)
        row=self.run["results"][0]
        row.update(response="fixture",invocation="observed",reviewer="test",review_mode="human")
        case=self.s["cases"][0]
        for c in case["criteria"]:
            row["judgments"][c["id"]].update(status="pass",evidence="fixture")
        self.assertEqual(score(self.s,self.run)["cases"][0]["status"],"blocked")
        row["invocation_evidence"]="controlled trace"
        critical=next(c for c in case["criteria"] if c["critical"])
        row["judgments"][critical["id"]]["status"]="fail"
        result=score(self.s,self.run)
        self.assertEqual(result["critical_failures"],1)
        self.assertFalse(result["release_eligible"])

    def test_invalid_critical_flag(self):
        self.s["cases"][0]["criteria"][0]["critical"]="true"
        with self.assertRaises(ValueError):
            score(self.s,prepare(self.s,"host","model","rev"))
