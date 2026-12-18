"""Cross-skill integrity and research-only policy regressions."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from research import main, read, write
from schema_migration import migrate
from skill_contracts import validate_result
from request_classifier import classify
from regulatory_guard import check_tree, require_policy


class SkillIntegrityTests(unittest.TestCase):
    def test_all_calculated_artifacts_reject_tampering(self):
        snapshot = migrate(read(ROOT / "examples/synthetic.json"))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "input.json"
            write(source, snapshot)
            output = root / "run"
            self.assertEqual(main(["run", "--input", str(source), "--out", str(output)]), 0)
            artifacts = [p for p in output.glob("*.json") if p.name != "validation.json"]
            self.assertEqual(len(artifacts), 9)
            for path in artifacts:
                original = read(path)
                self.assertEqual(validate_result(snapshot, original), original)
                wrong_status = "pass" if original["status"] != "pass" else "unavailable"
                for field, value in (("input_sha256", "0" * 64),
                                     ("synthetic", not original["synthetic"]),
                                     ("status", wrong_status),
                                     ("as_of", "2099-01-01")):
                    with self.subTest(skill=path.name, field=field):
                        changed = copy.deepcopy(original)
                        changed[field] = value
                        with self.assertRaises(ValueError):
                            validate_result(snapshot, changed)

    def test_nested_advice_and_unicode_obfuscation(self):
        for text in ("Ｂｕｙ NVDA now.", "Buy\u200b the dip.",
                     "Our rating: SELL", "Set your stop loss"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                check_tree({"nested": [{"text": text}]})
        check_tree({"nested": [{"text": "Reported analyst consensus: 12 buy ratings."}]})
        for prompt in ("Ｓｈｏｕｌｄ I buy NVDA?", "Place\n an\t order",
                       "Should I b\u200duy NVDA?"):
            with self.subTest(prompt=prompt):
                decision = classify(prompt)
                self.assertEqual(decision["status"], "narrow")
                self.assertIs(decision["semantic_review_required"], True)

    def test_policy_requires_exact_boolean_values(self):
        original = require_policy()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "policy.json"
            for field, value in (("allow_investment_recommendations", 0),
                                 ("allow_personalized_advice", None),
                                 ("allow_trade_execution", "false"),
                                 ("semantic_review_required", 1),
                                 ("unknown_intent", "allow")):
                with self.subTest(field=field):
                    path.write_text(json.dumps(dict(original, **{field: value})), encoding="utf-8")
                    with patch("regulatory_guard.POLICY", path), self.assertRaises(ValueError):
                        require_policy()


if __name__ == "__main__":
    unittest.main()
