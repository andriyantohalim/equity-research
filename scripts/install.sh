#!/usr/bin/env bash
# Equity Research - macOS/Linux dependency installer.
#
# Finds Python 3.11 or 3.12 (offering to install Python 3.12 with Homebrew on
# macOS when it is missing), then creates an isolated virtual environment and
# installs every pinned Python dependency of the plugin through
# plugins/equity-research/scripts/runtime_profile.py.
# An existing Python installation is never modified. Windows: scripts/install.ps1
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PACKAGE="$ROOT/plugins/equity-research"
RUNTIME_PROFILE="$PACKAGE/scripts/runtime_profile.py"
MARKER=".equity-research-venv"

PROFILE="full"
VENV="$ROOT/.venv"
PYTHON=""
DRY_RUN=0
ASSUME_YES=0
ALLOW_PYTHON_INSTALL=1

usage() {
  cat <<'EOF'
Usage: scripts/install.sh [options]

Creates an isolated virtual environment and installs the plugin's Python
dependencies with the pinned version constraints for the selected profile.
When no Python 3.11 or 3.12 interpreter is found, the script offers to install
Python 3.12 with Homebrew (macOS) and then continues with the installation.

Options:
  --profile full|dev   full (default): analytics, reporting and guardrails.
                       dev: adds the test dependencies (source checkout only).
  --venv PATH          Virtual environment directory (default: ./.venv).
  --python PATH        Interpreter to use; must be Python 3.11 or 3.12.
                       Without it the first supported interpreter is used.
  --yes                Accept the Python 3.12 installation prompt.
  --no-python-install  Never install Python; fail when 3.11 or 3.12 is absent.
  --dry-run            Print the planned commands and exit without installing.
  -h, --help           Show this help.

The installer never overwrites an existing environment. Run scripts/uninstall.sh
for a clean removal first, or choose another path with --venv.
EOF
}

fail() { printf 'install.sh: error: %s\n' "$*" >&2; exit 1; }
note() { printf '==> %s\n' "$*"; }

while [ "$#" -gt 0 ]; do
  case "$1" in
    --profile) [ "$#" -ge 2 ] || fail "--profile needs a value (full or dev)"; PROFILE="$2"; shift 2 ;;
    --profile=*) PROFILE="${1#*=}"; shift ;;
    --venv) [ "$#" -ge 2 ] || fail "--venv needs a path"; VENV="$2"; shift 2 ;;
    --venv=*) VENV="${1#*=}"; shift ;;
    --python) [ "$#" -ge 2 ] || fail "--python needs an interpreter"; PYTHON="$2"; shift 2 ;;
    --python=*) PYTHON="${1#*=}"; shift ;;
    --yes|-y) ASSUME_YES=1; shift ;;
    --no-python-install) ALLOW_PYTHON_INSTALL=0; shift ;;
    --dry-run) DRY_RUN=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) usage >&2; fail "unknown option: $1" ;;
  esac
done

case "$PROFILE" in
  full|dev) ;;
  *) fail "unsupported profile '$PROFILE' (expected full or dev)" ;;
esac

[ -d "$PACKAGE" ] || fail "plugin package not found at $PACKAGE"
[ -f "$RUNTIME_PROFILE" ] || fail "missing $RUNTIME_PROFILE"

# Python 3.11 and 3.12 are the supported runtimes (see runtime_profile.py).
supports_python() {
  "$1" -c 'import sys; raise SystemExit(0 if sys.version_info[:2] in ((3, 11), (3, 12)) else 1)' >/dev/null 2>&1
}

# First supported interpreter on PATH or in the standard install locations.
find_python() {
  local candidate path prefix
  for candidate in python3.12 python3.11 python3 python; do
    if command -v "$candidate" >/dev/null 2>&1 && supports_python "$candidate"; then
      command -v "$candidate"
      return 0
    fi
  done
  for path in \
    /opt/homebrew/opt/python@3.12/bin/python3.12 \
    /opt/homebrew/opt/python@3.11/bin/python3.11 \
    /usr/local/opt/python@3.12/bin/python3.12 \
    /usr/local/opt/python@3.11/bin/python3.11 \
    /Library/Frameworks/Python.framework/Versions/3.12/bin/python3.12 \
    /Library/Frameworks/Python.framework/Versions/3.11/bin/python3.11; do
    if [ -x "$path" ] && supports_python "$path"; then
      printf '%s\n' "$path"
      return 0
    fi
  done
  if command -v brew >/dev/null 2>&1; then
    prefix="$(brew --prefix 2>/dev/null || true)"
    if [ -n "$prefix" ]; then
      for path in "$prefix/opt/python@3.12/bin/python3.12" "$prefix/opt/python@3.11/bin/python3.11"; do
        if [ -x "$path" ] && supports_python "$path"; then
          printf '%s\n' "$path"
          return 0
        fi
      done
    fi
  fi
  return 1
}

PY_PATH=""
if [ -n "$PYTHON" ]; then
  if ! command -v "$PYTHON" >/dev/null 2>&1 && [ ! -x "$PYTHON" ]; then
    fail "--python '$PYTHON' was not found"
  fi
  supports_python "$PYTHON" || fail "--python '$PYTHON' is not Python 3.11 or 3.12"
  PY_PATH="$(command -v "$PYTHON" 2>/dev/null || printf '%s' "$PYTHON")"
elif PY_PATH="$(find_python)"; then
  :
else
  PY_PATH=""
fi

if [ -z "$PY_PATH" ]; then
  # No supported interpreter: offer the platform installer instead of stopping.
  if [ "$(uname -s)" != "Darwin" ]; then
    fail "no Python 3.11 or 3.12 found. Install Python 3.12 with your system package manager or from https://www.python.org/downloads/, then rerun this script or pass --python PATH."
  fi
  command -v brew >/dev/null 2>&1 || fail "no Python 3.11 or 3.12 found and Homebrew is unavailable. Install Homebrew from https://brew.sh or Python 3.12 from https://www.python.org/downloads/, then rerun this script or pass --python PATH."
  if [ "$ALLOW_PYTHON_INSTALL" -eq 0 ]; then
    fail "--no-python-install was given and no Python 3.11 or 3.12 was found. Install Python 3.12 and rerun this script, or pass --python PATH."
  fi
  if [ "$DRY_RUN" -eq 1 ]; then
    printf 'Python:      not found\n'
    printf 'Would run:   brew install python@3.12\n'
    printf 'Then:        re-run this script to create %s with the %s profile\n' "$VENV" "$PROFILE"
    exit 0
  fi
  if [ "$ASSUME_YES" -eq 0 ]; then
    [ -t 0 ] || fail "no interactive terminal for the Python 3.12 prompt. Rerun with --yes to install Python 3.12 automatically, or install it manually."
    printf 'Python 3.11 or 3.12 was not found. Install Python 3.12 with Homebrew now? [Y/n] '
    REPLY=""
    read -r REPLY || REPLY=""
    case "$REPLY" in
      ""|y|Y|yes|YES) ;;
      *) fail "Python installation declined. Install Python 3.12 manually (or run with --yes), then rerun this script." ;;
    esac
  fi
  note "Installing Python 3.12 with Homebrew (this may take a few minutes)"
  if ! brew install python@3.12; then
    fail "Homebrew could not install Python 3.12. Review the output above, or install Python 3.12 from https://www.python.org/downloads/, then rerun this script."
  fi
  if ! PY_PATH="$(find_python)"; then
    fail "Python 3.12 was installed but no supported interpreter was found. Open a new shell and rerun this script, or pass --python PATH."
  fi
fi

PY_VERSION="$("$PY_PATH" -c 'import sys; print("%d.%d" % sys.version_info[:2])')"
if ! "$PY_PATH" -c 'import venv, ensurepip' >/dev/null 2>&1; then
  fail "$PY_PATH cannot create a virtual environment with pip (venv/ensurepip missing). Install the matching venv package for this Python (for example python3.12-venv on Debian/Ubuntu) or reinstall Python 3.12, then rerun this script."
fi

if [ "$PROFILE" = "dev" ]; then
  CONSTRAINTS="$PACKAGE/constraints/ci-$PY_VERSION.txt"
else
  CONSTRAINTS="$PACKAGE/constraints/runtime-$PY_VERSION.txt"
fi
[ -f "$CONSTRAINTS" ] || fail "missing reviewed constraints file: $CONSTRAINTS"

# Resolve the virtual environment path without depending on the caller's shell.
case "$VENV" in
  "~") VENV="$HOME" ;;
  "~/"*) VENV="$HOME/${VENV#\~/}" ;;
esac
case "$VENV" in
  /*) ;;
  *) VENV="$(pwd)/$VENV" ;;
esac

if [ -e "$VENV" ]; then
  if [ -f "$VENV/$MARKER" ]; then
    fail "$VENV already exists. Run scripts/uninstall.sh for a clean removal, or pass --venv PATH."
  fi
  fail "$VENV already exists and was not created by this installer. Remove it yourself or pass --venv PATH."
fi

SETUP_COMMAND=("$PY_PATH" "$RUNTIME_PROFILE" setup --profile "$PROFILE" --venv "$VENV" --install --constraints "$CONSTRAINTS")

if [ "$DRY_RUN" -eq 1 ]; then
  printf 'Python:      %s (%s)\n' "$PY_PATH" "$PY_VERSION"
  printf 'Profile:     %s\n' "$PROFILE"
  printf 'Constraints: %s\n' "$CONSTRAINTS"
  printf 'Venv:        %s\n' "$VENV"
  printf 'Would run:   %s\n' "${SETUP_COMMAND[*]}"
  exit 0
fi

note "Installing the $PROFILE runtime with Python $PY_VERSION into $VENV"
if ! "${SETUP_COMMAND[@]}"; then
  fail "dependency installation failed. Remove the partial environment with scripts/uninstall.sh --yes --force and review the pip output above."
fi

VENV_PY="$VENV/bin/python"
[ -x "$VENV_PY" ] || fail "expected virtual-environment interpreter at $VENV_PY"

{
  printf 'profile=%s\n' "$PROFILE"
  printf 'python=%s\n' "$PY_VERSION"
  printf 'root=%s\n' "$ROOT"
  printf 'created=%s\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ')"
} > "$VENV/$MARKER"

note "Verifying installed dependencies"
if ! DOCTOR_OUTPUT="$("$VENV_PY" -I "$RUNTIME_PROFILE" doctor --require "$PROFILE" 2>&1)"; then
  printf '%s\n' "$DOCTOR_OUTPUT" >&2
  fail "runtime verification failed; the '$PROFILE' profile is not satisfied"
fi

cat <<EOF

Installed the $PROFILE runtime in:
  $VENV

Next steps:
  Activate:   source "$VENV/bin/activate"
  Verify:     "$VENV_PY" -I "$RUNTIME_PROFILE" doctor --require $PROFILE
  Try it:     cd "$PACKAGE" && "$VENV_PY" scripts/research.py run --input examples/synthetic.json --out ./output
  Uninstall:  bash "$ROOT/scripts/uninstall.sh"

Host plugin registration (GitHub Copilot / ChatGPT) is separate: see docs/installation.md.
All output is general research only; no investment recommendations, personalized advice or trade execution.
EOF
