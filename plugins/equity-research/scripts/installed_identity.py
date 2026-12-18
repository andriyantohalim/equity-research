"""Compute installed content identity without claiming marketplace provenance."""
import hashlib
import json
import re
from pathlib import Path

GROUPS = ("skills", "scripts", "references", "policies", "schemas", "constraints", "examples", "assets", "templates", "evals", "com.github.copilot", ".codex-plugin")
FILES = ("plugin.json", "requirements-reporting.txt", "requirements-guardrails.txt")
REQUIRED = ("plugin.json", ".codex-plugin/plugin.json", "skills/equity-research-orchestrator/SKILL.md",
            "skills/provider-capability-discovery/SKILL.md", "skills/equity-research-smoke-test/SKILL.md",
            "scripts/runtime_bootstrap.py", "policies/regulatory-content.json", "examples/synthetic.json")

def identify(root, expected_digest=None):
    root = Path(root).resolve(strict=True)
    members = {}
    paths = [root/name for name in FILES]
    for group in GROUPS:
        directory = root/group
        if directory.is_symlink():
            raise ValueError("Symlinked package directory")
        if directory.exists():
            paths.extend(directory.rglob("*"))
    for path in paths:
        rel = path.relative_to(root).as_posix()
        if "__pycache__" in path.parts or path.suffix in (".pyc", ".pyo"):
            continue
        if path.is_symlink():
            raise ValueError("Symlinked package member")
        if not path.is_file():
            continue
        if len(members) >= 5000 or path.stat().st_size > 10_000_000:
            raise ValueError("Package inventory exceeds bounds")
        if rel.startswith("constraints/ci-"):
            continue
        members[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
    if not set(REQUIRED) <= set(members):
        raise ValueError("Incomplete installed package")
    manifest = json.loads((root/"plugin.json").read_text(encoding="utf-8"))
    compat = json.loads((root/".codex-plugin/plugin.json").read_text(encoding="utf-8"))
    version = manifest.get("version")
    if manifest.get("name") != "equity-research" or not isinstance(version, str) or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError("Unexpected package identity")
    if any(compat.get(k) != manifest.get(k) for k in ("name", "version", "description")):
        raise ValueError("Manifest mismatch")
    digest = hashlib.sha256(json.dumps(members, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if expected_digest is not None and digest != expected_digest:
        raise ValueError("Installed package digest mismatch")
    return {"name": manifest["name"], "version": version, "content_sha256": digest,
            "member_count": len(members), "skill_count": sum(k.startswith("skills/") and k.endswith("/SKILL.md") for k in members),
            "expected_digest_matched": expected_digest is not None,
            "source_revision": "unknown", "host_acceptance": "not_established"}
