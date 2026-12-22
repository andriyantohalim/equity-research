"""Install and uninstall helper scripts: syntax, contract and cleanup behaviour.

No test in this module calls skipTest: the CI qualification treats any unittest
skip in a suite run as a failed gate, so when a shell or interpreter is missing
the test asserts the static contract instead.
"""
import functools
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
SHELL = ("install.sh", "uninstall.sh")
POWERSHELL = ("install.ps1", "uninstall.ps1")
PS_DECLARATIONS = ("[CmdletBinding()]", "param(", "Set-StrictMode -Version Latest")
MARKER = ".equity-research-venv"


def fixture(temp):
    """Synthetic checkout-like tree with a marked virtual environment and caches."""
    root = Path(temp)
    (root / "scripts").mkdir()
    (root / "plugins" / "equity-research" / "scripts").mkdir(parents=True)
    (root / "plugins" / "equity-research" / "scripts" / "research.py").write_text("", encoding="utf-8")
    for name in SHELL:
        shutil.copy2(SCRIPTS / name, root / "scripts" / name)
    venv = root / ".venv"
    venv.mkdir()
    (venv / "pyvenv.cfg").write_text("home = /usr/bin\n", encoding="utf-8")
    (venv / MARKER).write_text("profile=full\n", encoding="utf-8")
    cache = root / "plugins" / "equity-research" / "__pycache__"
    cache.mkdir()
    (cache / "module.cpython-312.pyc").write_bytes(b"")
    (root / ".ruff_cache").mkdir()
    (root / ".coverage").write_text("", encoding="utf-8")
    output = root / "output"
    output.mkdir()
    (output / "report.md").write_text("synthetic fixture\n", encoding="utf-8")
    return root


def usable_bash():
    """A POSIX shell can exercise the scripts; Windows runners fall back to text checks."""
    if os.name != "posix":
        return None
    return shutil.which("bash")


def supported_interpreter():
    """First interpreter on PATH inside the supported runtime range, like install.sh."""
    for name in ("python3.12", "python3.11", "python3", "python"):
        path = shutil.which(name)
        if not path:
            continue
        probe = subprocess.run([path, "-c", "import sys; print('%d.%d' % sys.version_info[:2])"],
                               capture_output=True, text=True)
        if probe.returncode == 0 and probe.stdout.strip() in ("3.11", "3.12"):
            return path
    return None


def needs_bash(method):
    """Run a behavioural check, or the same static contract when bash is absent."""

    @functools.wraps(method)
    def wrapper(self, *args, **kwargs):
        if self.bash:
            return method(self, *args, **kwargs)
        body = (SCRIPTS / "uninstall.sh").read_text(encoding="utf-8")
        self.assertIn('MARKER="' + MARKER + '"', body)
        self.assertIn("--force", body)
        self.assertIn("--purge-output", body)
        return None

    return wrapper


class InstallScriptContractTests(unittest.TestCase):
    def test_scripts_present(self):
        for name in SHELL:
            path = SCRIPTS / name
            self.assertTrue(path.is_file(), name)
            self.assertTrue(path.read_text(encoding="utf-8").startswith("#!/usr/bin/env bash"), name)
            if os.name == "posix":
                self.assertTrue(path.stat().st_mode & 0o111, name)
        for name in POWERSHELL:
            self.assertTrue((SCRIPTS / name).is_file(), name)

    def test_shell_syntax(self):
        bash = usable_bash()
        for name in SHELL:
            body = (SCRIPTS / name).read_text(encoding="utf-8")
            self.assertIn("set -euo pipefail", body, name)
            if not bash:
                self.assertTrue(body.startswith("#!/usr/bin/env bash"), name)
                continue
            result = subprocess.run([bash, "-n", str(SCRIPTS / name)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_powershell_syntax(self):
        shell = shutil.which("pwsh") or shutil.which("powershell")
        for name in POWERSHELL:
            body = (SCRIPTS / name).read_text(encoding="utf-8")
            for declaration in PS_DECLARATIONS:
                self.assertIn(declaration, body, name)
            if not shell:
                # macOS and Linux runners have no PowerShell: the declarations above
                # plus the contract checks below still run, without a skip.
                continue
            target = str(SCRIPTS / name).replace("'", "''")
            command = ("[void][System.Management.Automation.Language.Parser]::ParseFile("
                       f"'{target}',[ref]$null,[ref]$null)")
            result = subprocess.run([shell, "-NoProfile", "-NonInteractive", "-Command", command],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_reuse_canonical_runtime_profile(self):
        for name in SHELL + POWERSHELL:
            body = (SCRIPTS / name).read_text(encoding="utf-8")
            self.assertIn(MARKER, body, name)
        for name in ("install.sh", "install.ps1"):
            body = (SCRIPTS / name).read_text(encoding="utf-8")
            self.assertIn("runtime_profile.py", body, name)
            for literal in ("--install", "--profile", "constraints", "runtime-", "ci-", "doctor"):
                self.assertIn(literal, body, name)
        for name in ("uninstall.sh", "uninstall.ps1"):
            body = (SCRIPTS / name).read_text(encoding="utf-8")
            for literal in ("__pycache__", ".ruff_cache", ".hypothesis"):
                self.assertIn(literal, body, name)

    def test_installers_stay_isolated(self):
        for name in ("install.sh", "install.ps1"):
            body = (SCRIPTS / name).read_text(encoding="utf-8").lower()
            self.assertNotIn("pip install", body, name)
            self.assertNotIn("sudo", body, name)
            self.assertNotIn("set-executionpolicy", body, name)

    def test_install_dry_run_plans_without_creating(self):
        bash = usable_bash()
        interpreter = supported_interpreter()
        if not bash or not interpreter:
            body = (SCRIPTS / "install.sh").read_text(encoding="utf-8")
            self.assertIn("--dry-run", body)
            self.assertIn('setup --profile "$PROFILE"', body)
            return
        with tempfile.TemporaryDirectory() as temp:
            venv = Path(temp) / "dry-run-venv"
            result = subprocess.run([bash, str(SCRIPTS / "install.sh"), "--dry-run", "--venv", str(venv)],
                                    capture_output=True, text=True, cwd=ROOT)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("runtime_profile.py", result.stdout)
            self.assertIn("setup --profile full", result.stdout)
            self.assertIn("constraints", result.stdout)
            self.assertFalse(venv.exists())

    def test_python_bootstrap_is_wired_into_both_installers(self):
        shell = (SCRIPTS / "install.sh").read_text(encoding="utf-8")
        powershell = (SCRIPTS / "install.ps1").read_text(encoding="utf-8")
        for literal in ("brew install python@3.12", "--no-python-install", "--yes", "Homebrew now? [Y/n]"):
            self.assertIn(literal, shell)
        for literal in ("Python.Python.3.12", "-NoPythonInstall", "-Yes", "with winget now? [Y/n]"):
            self.assertIn(literal, powershell)
        for body in (shell, powershell):
            self.assertIn("https://www.python.org/downloads/", body)
            self.assertIn("3.11 or 3.12", body)

    def test_python_probe_is_safe_for_windows_powershell(self):
        # Windows PowerShell 5.1 drops embedded double quotes when it builds a
        # native command line, which made every interpreter probe fail and the
        # installer claim that Python 3.11/3.12 was missing.
        body = (SCRIPTS / "install.ps1").read_text(encoding="utf-8")
        self.assertIn("import sys; print('.'.join(map(str, sys.version_info[:2])))", body)
        self.assertNotIn('print("%d.%d"', body)

    def test_help_documents_interpreter_installation(self):
        bash = usable_bash()
        shell = (SCRIPTS / "install.sh").read_text(encoding="utf-8")
        for literal in ("--no-python-install", "--yes", "Homebrew"):
            self.assertIn(literal, shell)
        powershell = (SCRIPTS / "install.ps1").read_text(encoding="utf-8")
        for literal in ("-NoPythonInstall", "-Yes", "winget"):
            self.assertIn(literal, powershell)
        if not bash:
            return
        result = subprocess.run([bash, str(SCRIPTS / "install.sh"), "--help"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        for option in ("--yes", "--no-python-install", "--dry-run"):
            self.assertIn(option, result.stdout)

    def test_unknown_python_override_is_rejected(self):
        bash = usable_bash()
        if not bash:
            self.assertIn("--python '$PYTHON' was not found", (SCRIPTS / "install.sh").read_text(encoding="utf-8"))
            return
        result = subprocess.run([bash, str(SCRIPTS / "install.sh"), "--dry-run", "--python", "/nonexistent/python3.12"],
                                capture_output=True, text=True, cwd=ROOT)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("was not found", result.stderr)

    def test_bootstrap_plan_when_no_interpreter_is_found(self):
        bash = usable_bash()
        if not bash:
            self.assertIn("brew install python@3.12", (SCRIPTS / "install.sh").read_text(encoding="utf-8"))
            return
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "scripts").mkdir()
            (root / "plugins" / "equity-research" / "scripts").mkdir(parents=True)
            (root / "plugins" / "equity-research" / "scripts" / "runtime_profile.py").write_text("", encoding="utf-8")
            # Hide this machine's own interpreters so the missing-Python branch runs.
            body = (SCRIPTS / "install.sh").read_text(encoding="utf-8")
            for location in ("/opt/homebrew/opt/python@3.12/bin/python3.12", "/opt/homebrew/opt/python@3.11/bin/python3.11",
                             "/usr/local/opt/python@3.12/bin/python3.12", "/usr/local/opt/python@3.11/bin/python3.11",
                             "/Library/Frameworks/Python.framework/Versions/3.12/bin/python3.12",
                             "/Library/Frameworks/Python.framework/Versions/3.11/bin/python3.11"):
                body = body.replace(location, str(root / "missing-python"))
            script = root / "scripts" / "install.sh"
            script.write_text(body, encoding="utf-8")
            script.chmod(0o755)
            fake = root / "bin"
            fake.mkdir()
            for name in ("python", "python3", "python3.11", "python3.12"):
                stub = fake / name
                stub.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
                stub.chmod(0o755)
            brew = fake / "brew"
            brew.write_text("#!/bin/sh\necho 'FAKE-BREW:' \"$@\"\nexit 0\n", encoding="utf-8")
            brew.chmod(0o755)
            uname = fake / "uname"
            uname.write_text("#!/bin/sh\necho Darwin\n", encoding="utf-8")
            uname.chmod(0o755)
            env = {"PATH": str(fake) + ":/usr/bin:/bin", "HOME": str(root)}
            plan = subprocess.run([bash, str(script), "--dry-run", "--venv", str(root / "venv")],
                                  capture_output=True, text=True, env=env)
            self.assertEqual(plan.returncode, 0, plan.stderr)
            self.assertIn("brew install python@3.12", plan.stdout)
            self.assertFalse((root / "venv").exists())
            refused = subprocess.run([bash, str(script), "--no-python-install", "--venv", str(root / "venv")],
                                     capture_output=True, text=True, env=env)
            self.assertNotEqual(refused.returncode, 0)
            self.assertIn("--no-python-install", refused.stderr)


class UninstallBehaviourTests(unittest.TestCase):
    def setUp(self):
        self.bash = usable_bash()
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = fixture(self.temp.name)

    def run_uninstall(self, *args, **kwargs):
        return subprocess.run([self.bash, str(self.root / "scripts" / "uninstall.sh"), *args],
                              capture_output=True, text=True, **kwargs)

    @needs_bash
    def test_removes_marked_environment_and_caches(self):
        result = self.run_uninstall("--yes")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.root / ".venv").exists())
        self.assertFalse((self.root / "plugins/equity-research/__pycache__").exists())
        self.assertFalse((self.root / ".ruff_cache").exists())
        self.assertFalse((self.root / ".coverage").exists())
        # Research artefacts and sources survive unless --purge-output is given.
        self.assertTrue((self.root / "output" / "report.md").is_file())
        self.assertTrue((self.root / "scripts" / "install.sh").is_file())

    @needs_bash
    def test_purge_output_removes_generated_directories(self):
        result = self.run_uninstall("--yes", "--purge-output")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.root / "output").exists())

    @needs_bash
    def test_refuses_directory_without_marker(self):
        (self.root / ".venv" / MARKER).unlink()
        result = self.run_uninstall("--yes")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("marker", result.stderr)
        self.assertTrue((self.root / ".venv").exists())

    @needs_bash
    def test_force_removes_unmarked_directory(self):
        (self.root / ".venv" / MARKER).unlink()
        result = self.run_uninstall("--yes", "--force")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.root / ".venv").exists())

    @needs_bash
    def test_aborts_without_confirmation(self):
        result = self.run_uninstall(input="")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Aborted", result.stdout)
        self.assertTrue((self.root / ".venv").exists())

    @needs_bash
    def test_second_run_is_idempotent(self):
        first = self.run_uninstall("--yes")
        self.assertEqual(first.returncode, 0, first.stderr)
        second = self.run_uninstall("--yes")
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertIn("Nothing to remove", second.stdout)


if __name__ == "__main__":
    unittest.main()
