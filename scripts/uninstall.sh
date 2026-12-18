#!/usr/bin/env bash
# Equity Research - macOS/Linux uninstaller.
#
# Removes the virtual environment created by scripts/install.sh and the generated
# Python caches so the checkout is clean for a fresh installation. Source files,
# git history and research snapshots are never touched. Windows: scripts/uninstall.ps1
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PACKAGE="$ROOT/plugins/equity-research"
MARKER=".equity-research-venv"

VENV="$ROOT/.venv"
ASSUME_YES=0
FORCE=0
PURGE_OUTPUT=0
REMOVED=0

usage() {
  cat <<'EOF'
Usage: scripts/uninstall.sh [options]

Removes the virtual environment created by scripts/install.sh, plus generated
Python caches (__pycache__, .ruff_cache, .hypothesis, .pytest_cache, .mypy_cache,
.coverage*), leaving a clean state for reinstallation.

Options:
  --venv PATH      Virtual environment directory (default: ./.venv).
  --yes            Do not ask for confirmation (required when not interactive).
  --force          Remove the directory even without the installer marker file.
  --purge-output   Also delete generated research output directories
                   (./output and plugins/equity-research/output).
  -h, --help       Show this help.

Only a directory that carries the installer marker is deleted by default.
Git history, source files and snapshots are not modified. Host plugin
registration is removed in the host (see docs/installation.md).
EOF
}

fail() { printf 'uninstall.sh: error: %s\n' "$*" >&2; exit 1; }
note() { printf '==> %s\n' "$*"; }

while [ "$#" -gt 0 ]; do
  case "$1" in
    --venv) [ "$#" -ge 2 ] || fail "--venv needs a path"; VENV="$2"; shift 2 ;;
    --venv=*) VENV="${1#*=}"; shift ;;
    --yes|-y) ASSUME_YES=1; shift ;;
    --force) FORCE=1; shift ;;
    --purge-output) PURGE_OUTPUT=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) usage >&2; fail "unknown option: $1" ;;
  esac
done

case "$VENV" in
  "~") VENV="$HOME" ;;
  "~/"*) VENV="$HOME/${VENV#\~/}" ;;
esac
case "$VENV" in
  /*) ;;
  *) VENV="$(pwd)/$VENV" ;;
esac

[ "$VENV" != "/" ] || fail "refusing to remove /"
[ "$VENV" != "$ROOT" ] || fail "refusing to remove the repository root"
[ "$VENV" != "$HOME" ] || fail "refusing to remove the home directory"

if [ -e "$VENV" ] && [ "$FORCE" -eq 0 ] && [ ! -f "$VENV/$MARKER" ]; then
  fail "$VENV was not created by scripts/install.sh (marker $MARKER missing). Pass --force to remove it anyway."
fi

if [ "$ASSUME_YES" -eq 0 ]; then
  printf 'Remove %s and generated Python caches under %s? [y/N] ' "$VENV" "$ROOT"
  REPLY=""
  read -r REPLY || REPLY=""
  case "$REPLY" in
    y|Y|yes|YES) ;;
    *) printf 'Aborted; nothing was removed.\n'; exit 0 ;;
  esac
fi

if [ -e "$VENV" ]; then
  rm -rf -- "$VENV"
  note "Removed virtual environment: $VENV"
  REMOVED=1
fi

while IFS= read -r -d '' dir; do
  rm -rf -- "$dir"
  note "Removed cache: ${dir#"$ROOT"/}"
  REMOVED=1
done < <(find "$ROOT" \( -path "$ROOT/.git" -o -path "$VENV" -o -name '.venv*' \) -prune -o -type d \
  \( -name '__pycache__' -o -name '.ruff_cache' -o -name '.hypothesis' \
     -o -name '.pytest_cache' -o -name '.mypy_cache' \) -prune -print0)

while IFS= read -r -d '' file; do
  rm -f -- "$file"
  note "Removed coverage data: ${file#"$ROOT"/}"
  REMOVED=1
done < <(find "$ROOT" \( -path "$ROOT/.git" -o -path "$VENV" -o -name '.venv*' \) -prune -o -type f -name '.coverage*' -print0)

if [ "$PURGE_OUTPUT" -eq 1 ]; then
  for output_dir in "$ROOT/output" "$PACKAGE/output"; do
    if [ -e "$output_dir" ]; then
      rm -rf -- "$output_dir"
      note "Removed generated output: $output_dir"
      REMOVED=1
    fi
  done
fi

if [ "$REMOVED" -eq 0 ]; then
  printf 'Nothing to remove; the checkout is already clean.\n'
else
  cat <<EOF

Uninstall complete. The source checkout, git history and committed files are unchanged.

  Reinstall: bash "$ROOT/scripts/install.sh"

If the plugin is still registered in GitHub Copilot or ChatGPT, remove it in the
host (Customize > Installed, or Plugins) and keep the marketplace only if you
still need it. See docs/installation.md.
EOF
fi
