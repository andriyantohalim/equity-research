"""Validate skill-relative and package-root references without relying on CWD."""
import re
import posixpath
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/"plugins/equity-research"
REL=re.compile(r"\.\./\.\./references/[A-Za-z0-9_.-]+\.md")
ROOT_REF=re.compile(r"(?<![\w/])(?:references|policies)/[A-Za-z0-9_.-]+\.(?:md|json)")

def check_members(files):
    for key,data in files.items():
        if not re.fullmatch(r"skills/[^/]+/SKILL\.md",key):
            continue
        body=data.decode("utf-8")
        targets={posixpath.normpath(posixpath.join(posixpath.dirname(key),ref)) for ref in REL.findall(body)}
        targets.update(ROOT_REF.findall(body))
        for target in targets:
            if target not in files:
                raise ValueError(f"Unresolved skill reference: {key}: {target}")

def check(root=ROOT):
    files={p.relative_to(root).as_posix():p.read_bytes() for group in ("skills","references","policies") for p in (root/group).rglob("*") if p.is_file()}
    check_members(files)

if __name__=="__main__":
    check()
    print("Skill references resolved")
