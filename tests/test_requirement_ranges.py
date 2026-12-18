"""Declared requirement ranges must be satisfied by every locked version.

The 2026-12-18 Pillow/cryptography advisory fix was blocked because the declared
upper bounds sat below the fixed releases. This test fails when a range and its
constraint files drift apart in either direction.
"""
import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "plugins" / "equity-research"
HAVE_PACKAGING = importlib.util.find_spec("packaging") is not None
if HAVE_PACKAGING:
    from packaging.requirements import Requirement
    from packaging.version import Version

sys.path.insert(0, str(PKG / "scripts"))
from dependency_lock import canonical, pins


def requirements(name):
    for line in (PKG / name).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        yield Requirement(line)


def locked_versions(path):
    return {canonical(k): v for k, v in pins(path).items()}


@unittest.skipUnless(HAVE_PACKAGING, "packaging is unavailable")
class RequirementRangeTests(unittest.TestCase):
    def test_runtime_and_ci_locks_include_every_declared_requirement(self):
        runtime_requirements = [*requirements("requirements-reporting.txt"), *requirements("requirements-guardrails.txt")]
        for py in ("3.11", "3.12"):
            runtime = locked_versions(PKG / "constraints" / f"runtime-{py}.txt")
            ci = locked_versions(PKG / "constraints" / f"ci-{py}.txt")
            for requirement in [*runtime_requirements, *requirements("requirements-testing.txt")]:
                self.assertIn(canonical(requirement.name), ci, f"{requirement.name} missing from ci-{py}.txt")
            for requirement in runtime_requirements:
                self.assertIn(canonical(requirement.name), runtime, f"{requirement.name} missing from runtime-{py}.txt")

    def test_locked_versions_satisfy_declared_ranges(self):
        runtime_requirements = [*requirements("requirements-reporting.txt"), *requirements("requirements-guardrails.txt")]
        testing_requirements = list(requirements("requirements-testing.txt"))
        for py in ("3.11", "3.12"):
            runtime = locked_versions(PKG / "constraints" / f"runtime-{py}.txt")
            ci = locked_versions(PKG / "constraints" / f"ci-{py}.txt")
            for requirement, lock, label in (
                *[(r, runtime, f"runtime-{py}.txt") for r in runtime_requirements],
                *[(r, ci, f"ci-{py}.txt") for r in testing_requirements],
            ):
                version = lock[canonical(requirement.name)]
                self.assertTrue(
                    requirement.specifier.contains(Version(version), prereleases=True),
                    f"{requirement} is not satisfied by locked {version} in {label}",
                )

    def test_ci_locks_are_a_superset_of_runtime_locks(self):
        for py in ("3.11", "3.12"):
            runtime = locked_versions(PKG / "constraints" / f"runtime-{py}.txt")
            ci = locked_versions(PKG / "constraints" / f"ci-{py}.txt")
            for name, version in runtime.items():
                self.assertEqual(ci.get(name), version, f"{name} differs between runtime-{py} and ci-{py}")


if __name__ == "__main__":
    unittest.main()
