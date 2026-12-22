"""Synchronize and validate per-skill regulatory preflights."""
import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "plugins/equity-research"
START = "<!-- regulatory-preflight:v1 -->"
END = "<!-- /regulatory-preflight -->"
ENTRY = {
    "equity-regulatory-guardrails": "Apply this preflight within this skill; do not recursively invoke it.",
    "equity-research-smoke-test": "Apply the boundary locally without another skill or external calls; preserve the exact smoke marker.",
}
DEFAULT = "Load and apply `equity-regulatory-guardrails` before execution and review the complete output."

def member_text(data):
    # Committed blobs are LF-only, but a Windows checkout with core.autocrlf=true
    # (or a CRLF archive member) delivers identical content with CRLF; the
    # structural comparison below must not depend on the local line endings.
    return data.decode().replace("\r\n", "\n")

def expected(template, name):
    if template.count("{{ENTRYPOINT}}") != 1 or not template.startswith(START) or not template.rstrip().endswith(END):
        raise ValueError("Invalid canonical preflight")
    return template.strip().replace("{{ENTRYPOINT}}", ENTRY.get(name, DEFAULT))

def check_members(files):
    required = ("references/mandatory-preflight.md", "references/research-output-boundaries.md", "policies/regulatory-content.json", "skills/equity-regulatory-guardrails/SKILL.md")
    for key in required:
        if key not in files:
            raise ValueError("Missing policy member: " + key)
    template = member_text(files[required[0]])
    skills = [k for k in files if re.fullmatch(r"skills/[^/]+/SKILL\.md", k)]
    for k in skills:
        body = member_text(files[k])
        block = expected(template, k.split("/")[1])
        parts = body.split("\n---\n", 1)
        if not body.startswith("---\n") or len(parts)!=2 or body.count(START)!=1 or body.count(END)!=1 or not parts[1].lstrip().startswith(block+"\n"):
            raise ValueError("Missing or modified preflight: " + k)

def sync(root=ROOT, write=False):
    template = (root / "references/mandatory-preflight.md").read_text(encoding="utf-8")
    paths = sorted((root / "skills").glob("*/SKILL.md"))
    if write:
        for path in paths:
            body = path.read_text(encoding="utf-8")
            body = re.sub(r"<!-- regulatory-preflight:[^>]+ -->.*?<!-- /regulatory-preflight -->\s*", "", body, flags=re.S)
            head, rest = body.split("\n---\n", 1)
            path.write_text(head+"\n---\n\n"+expected(template,path.parent.name)+"\n\n"+rest.lstrip(), encoding="utf-8")
    members = {path.relative_to(root).as_posix(): path.read_bytes() for path in paths}
    for key in ("references/mandatory-preflight.md","references/research-output-boundaries.md","policies/regulatory-content.json"):
        members[key]=(root/key).read_bytes()
    check_members(members)

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    sync(write=parser.parse_args().write)
    print("All skill preflights validated")
