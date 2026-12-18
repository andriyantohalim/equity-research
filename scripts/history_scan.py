"""Read-only scan of every reachable commit for credentials and risky paths."""
import argparse
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PATTERNS = {
    "private_key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "openai_key": re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"),
    "github_token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}"),
    "aws_key": re.compile(r"\bAKIA[0-9A-Z]{16}"),
    "slack_token": re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}"),
    "google_key": re.compile(r"\bAIza[0-9A-Za-z_-]{35}"),
    "jwt": re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\."),
    "bearer": re.compile(r"\bBearer\s+[A-Za-z0-9._~-]{24,}"),
    "assigned_secret": re.compile(
        r"(?i)\b(?:api[_-]?key|secret|password|passwd|token)\b\s*[:=]\s*['\"]([^'\"]{8,})['\"]"),
}
PLACEHOLDER = re.compile(
    r"(?i)synthetic|example|fixture|placeholder|redacted|dummy|changeme|sample|test[_-]?secret|your[_-]")
SUSPICIOUS_PATH = re.compile(r"""(?ix)
    (^|/)(\.env(\..*)?|\.netrc|\.npmrc|\.pypirc|id_rsa|id_ed25519|credentials(\.\w+)?|\.aws/.*)
    |\.(pem|key|p12|pfx|jks|keystore|sqlite|db)$
""")
TEMPLATES = (".env.example", ".env.sample")


def _git(root, *args):
    completed = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, errors="replace")
    if completed.returncode != 0:
        raise ValueError("git failed: " + " ".join(args) + ": " + completed.stderr.strip()[:200])
    return completed.stdout


def scan(root=ROOT):
    """Return a deterministic report over every commit reachable from any ref."""
    root = Path(root)
    log = _git(root, "log", "--all", "-p", "--unified=0", "--no-color", "--format=COMMIT %H")
    findings, commit = [], None
    for line in log.splitlines():
        if line.startswith("COMMIT "):
            commit = line.split()[1][:12]
            continue
        if not line.startswith("+") or line.startswith("+++"):
            continue
        body = line[1:]
        for name, pattern in PATTERNS.items():
            match = pattern.search(body)
            if not match:
                continue
            if name == "assigned_secret" and PLACEHOLDER.search(match.group(1)):
                continue
            findings.append({"pattern": name, "commit": commit, "excerpt": body.strip()[:160]})
    paths = sorted({
        path for path in _git(root, "log", "--all", "--pretty=format:", "--name-only", "--diff-filter=A").splitlines()
        if SUSPICIOUS_PATH.search(path) and not path.endswith(TEMPLATES)
    })
    findings = list({(f["pattern"], f["commit"], f["excerpt"]): f for f in findings}.values())
    commits = len(_git(root, "rev-list", "--all").split())
    return {"commits": commits, "secret_findings": findings, "suspicious_paths": paths,
            "status": "clean" if not findings and not paths else "findings",
            "scope": "Read-only pattern scan of added lines in every reachable commit; not proof of absence."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    try:
        report = scan()
        with Path(args.out).open("x", encoding="utf-8") as handle:
            json.dump(report, handle, indent=2)
        print(report["status"], report["commits"])
        return 0 if report["status"] == "clean" else 2
    except (OSError, ValueError):
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
