"""One canonical numeric admission guard; analytics modules only choose a domain."""
import ast
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

from numeric_guard import MAGNITUDE_LIMIT, bounded, finite

GUARDS = ("finite", "bounded")


class CanonicalNumericGuardTests(unittest.TestCase):
    def test_finite_admits_only_real_finite_numbers(self):
        self.assertTrue(finite(0))
        self.assertTrue(finite(-1.5))
        self.assertFalse(finite(True), "bool is not a measurement")
        self.assertFalse(finite("1"))
        self.assertFalse(finite(None))
        self.assertFalse(finite(float("nan")))
        self.assertFalse(finite(float("inf")))
        self.assertFalse(finite(10 ** 400), "int too large for float math must not raise")

    def test_bounded_applies_the_declared_magnitude_limit(self):
        self.assertEqual(MAGNITUDE_LIMIT, 1e100)
        self.assertTrue(bounded(1e100))
        self.assertFalse(bounded(1e101))
        self.assertFalse(bounded(float("nan")))
        self.assertFalse(bounded(10 ** 400))
        self.assertFalse(bounded(True))

    def test_screen_domains_are_delegated_not_reimplemented(self):
        import advanced_common
        import dividend_metrics
        import financial_analytics
        import financial_health
        import providers
        import valuation_metrics

        # Bounded screens keep the 1e100 cap; unbounded columns accept wider finite values.
        for guard in (advanced_common.finite, financial_health.num, dividend_metrics._num):
            self.assertTrue(guard(1e100))
            self.assertFalse(guard(1e101))
            self.assertFalse(guard(float("nan")))
        for guard in (financial_analytics.finite, providers.finite, valuation_metrics.finite):
            self.assertTrue(guard(1e101))
            self.assertFalse(guard(float("nan")))

    def test_no_module_redefines_the_guard(self):
        # service_contracts.bounded bounds request payload size and is unrelated to numeric admission.
        defined = {}
        for path in sorted(SCRIPTS.glob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in tree.body:
                if isinstance(node, ast.FunctionDef) and node.name in GUARDS:
                    defined.setdefault(node.name, []).append(path.name)
        self.assertEqual(defined["finite"], ["numeric_guard.py"])
        self.assertIn("numeric_guard.py", defined["bounded"])
        self.assertEqual(set(defined["bounded"]), {"numeric_guard.py", "service_contracts.py"})


if __name__ == "__main__":
    unittest.main()
