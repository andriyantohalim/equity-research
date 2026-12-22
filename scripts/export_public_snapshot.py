"""Build a single-commit public source snapshot that carries no private Git history."""
import argparse
import hashlib
import json
import os
import subprocess
import tarfile
import io
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from history_scan import scan as history_scan

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MESSAGE = "Public source snapshot of equity-research {version}"


def _git(root, *args, check=True):
    completed = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, errors="replace")
    if check and completed.returncode != 0:
        raise ValueError("git failed: " + " ".join(args) + ": " + completed.stderr.strip()[:200])
    return completed


def _identity(root):
    name = _git(root, "config", "user.name", check=False).stdout.strip() or "Public Snapshot"
    email = _git(root, "config", "user.email", check=False).stdout.strip() or "snapshot@example.invalid"
    return name, email


def _extract(root, revision, destination):
    # core.autocrlf would make git archive hand back CRLF copies on Windows, so the
    # snapshot bytes and their recorded digests would differ from the stored blobs.
    archive = subprocess.run(["git", "-C", str(root), "-c", "core.autocrlf=false", "archive", "--format=tar", revision],
                             capture_output=True)
    if archive.returncode != 0:
        raise ValueError("git archive failed")
    count = 0
    with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as tar:
        for member in tar.getmembers():
            name = member.name
            if member.isdir():
                continue
            if not member.isfile() or name.startswith("/") or ".." in Path(name).parts:
                raise ValueError("Unsupported archive member: " + name)
            target = destination / name
            target.parent.mkdir(parents=True, exist_ok=True)
            data = tar.extractfile(member).read()
            target.write_bytes(data)
            os.chmod(target, 0o755 if member.mode & 0o111 else 0o644)
            count += 1
    return count


def _members(destination):
    digests = {}
    for path in sorted(destination.rglob("*")):
        if not path.is_file() or ".git" in path.parts:
            continue
        digests[path.relative_to(destination).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return digests


def export(out, revision="HEAD", root=ROOT, message=None, author_name=None, author_email=None):
    root = Path(root).resolve()
    out = Path(out).resolve()
    if out == root or root in out.parents:
        raise ValueError("Snapshot must be written outside the repository")
    if out.exists() and any(out.iterdir()):
        raise ValueError("Snapshot target must be new or empty")
    if _git(root, "status", "--porcelain", "--untracked-files=normal").stdout.strip():
        raise ValueError("Clean checkout required")
    revision_sha = _git(root, "rev-parse", revision + "^{commit}").stdout.strip()
    tree_sha = _git(root, "rev-parse", revision + "^{tree}").stdout.strip()
    report = history_scan(root)
    if report["status"] != "clean":
        raise ValueError("History scan did not come back clean; refusing to export")
    out.mkdir(parents=True, exist_ok=True)
    files = _extract(root, revision_sha, out)
    version = json.loads((out / "plugins" / "equity-research" / "plugin.json").read_text(encoding="utf-8"))["version"]
    default_name, default_email = _identity(root)
    name, email = author_name or default_name, author_email or default_email
    _git(out, "init", "-q", "-b", "main")
    _git(out, "add", "-A")
    _git(out, "-c", "user.name=" + name, "-c", "user.email=" + email,
         "commit", "-q", "-m", (message or DEFAULT_MESSAGE.format(version=version)))
    snapshot_commit = _git(out, "rev-parse", "HEAD").stdout.strip()
    if _git(out, "rev-list", "--count", "HEAD").stdout.strip() != "1":
        raise ValueError("Snapshot must contain exactly one commit")
    if _git(out, "rev-parse", "HEAD^", check=False).returncode == 0:
        raise ValueError("Snapshot commit must have no parent")
    manifest = {"version": 1, "plugin_version": version, "source_revision": revision_sha, "source_tree": tree_sha,
                "snapshot_commit": snapshot_commit, "files": files, "members": _members(out),
                "history_scan": {"commits": report["commits"], "status": report["status"]},
                "scope": "Single-commit public source snapshot; original Git history is not included."}
    manifest_path = out.with_name(out.name + ".manifest.json")
    with manifest_path.open("x", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    parser.add_argument("--revision", default="HEAD")
    parser.add_argument("--message")
    parser.add_argument("--author-name", help="Public commit author; defaults to the repository git config")
    parser.add_argument("--author-email", help="Use a noreply address so a personal email is not published")
    args = parser.parse_args()
    try:
        manifest = export(args.out, args.revision, message=args.message,
                          author_name=args.author_name, author_email=args.author_email)
        print(manifest["snapshot_commit"], len(manifest["members"]), "members")
        return 0
    except (OSError, ValueError):
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
