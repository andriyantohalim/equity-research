"""Build a private staging ZIP of the public research-only plugin from a clean commit.
No publishing or submission; the archive must be tested and reviewed separately.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
import subprocess
import zipfile

ROOT=Path(__file__).resolve().parents[1]
PREFIX="plugins/equity-research/"
DIRS={"skills","scripts","references","schemas","policies","examples","evals","com.github.copilot",".codex-plugin","assets","templates"}
FILES={"plugin.json","LICENSE","requirements-reporting.txt","requirements-guardrails.txt"}

def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT)

def allowed(path):
    if not path.startswith(PREFIX):
        return False
    rel=path[len(PREFIX):]
    # ZIP names must be portable and unambiguous before any extraction.
    if not re.fullmatch(r"[A-Za-z0-9_.\-/]+",rel) or any(x in ("",".","..") for x in rel.split("/")):
        return False
    if any(x.rstrip(". ")!=x or x.split(".")[0].upper() in {"CON","PRN","AUX","NUL",*(f"COM{i}" for i in range(1,10)),*(f"LPT{i}" for i in range(1,10))} for x in rel.split("/")):
        return False
    parts=Path(rel).parts
    if not parts or any(x in ("..","__pycache__","output","cache",".venv") for x in parts):
        return False
    if rel in FILES or rel in {"constraints/runtime-3.11.txt","constraints/runtime-3.12.txt"} or rel in {f"assets/icon-{size}.png" for size in (32, 128, 512, 1024)}:
        return True
    return parts[0] in DIRS and Path(rel).suffix.lower() in (".md",".py",".json",".txt",".svg",".css",".html",".j2")

def build(out):
    out=Path(out).resolve()
    if out.exists():
        raise ValueError("Use a new output directory")
    if git("status","--porcelain","--untracked-files=normal").strip():
        raise ValueError("Clean checkout required")
    rev=git("rev-parse","HEAD").decode().strip()
    entries=git("ls-tree","-r","-z",rev).split(b"\0")
    files={}
    for entry in entries:
        if not entry:
            continue
        info,path=entry.decode("utf-8").split("\t",1)
        mode,kind,blob=info.split()
        if not allowed(path):
            continue
        if kind!="blob" or mode not in ("100644","100755"):
            raise ValueError("Non-regular file in package")
        data=git("cat-file","blob",blob)
        if len(data)>10_000_000:
            raise ValueError("Oversized package member")
        files[path[len(PREFIX):]]=data
    for required in ("plugin.json",".codex-plugin/plugin.json","policies/guardrails.json","scripts/publication.py","scripts/thesis.py","policies/regulatory-content.json","scripts/regulatory_guard.py","scripts/request_classifier.py","skills/equity-regulatory-guardrails/SKILL.md"):
        if required not in files:
            raise ValueError("Required package member missing")
    policy=json.loads(files["policies/guardrails.json"])
    if policy["publication"].get("distribution")!="public_research_only":
        raise ValueError("Direct-install source must already be research-only")
    regulatory_policy=json.loads(files["policies/regulatory-content.json"])
    if regulatory_policy.get("scope")!="general_research_only" or any(regulatory_policy.get(k) is not False for k in ("allow_investment_recommendations","allow_personalized_advice","allow_trade_execution")) or regulatory_policy.get("semantic_review_required") is not True:
        raise ValueError("Unsafe regulatory policy")
    from sync_skill_policies import check_members
    check_members(files)
    from validate_package_paths import check_members as check_paths
    check_paths(files)
    from validate_runtime_package import check_members as check_runtime
    check_runtime(files)
    manifest=json.loads(files["plugin.json"])
    fallback=json.loads(files[".codex-plugin/plugin.json"])
    if any(manifest[k]!=fallback[k] for k in ("name","version","description")):
        raise ValueError("Manifest mismatch")
    # Do not stage any private keys or untracked datasets; audit the tracked allowlist separately.
    if git("rev-parse","HEAD").decode().strip()!=rev or git("status","--porcelain","--untracked-files=normal").strip():
        raise ValueError("Checkout changed while packaging")
    if len({k.casefold() for k in files})!=len(files):
        raise ValueError("Case-insensitive package path collision")
    from archive_limits import MAX_MEMBERS,MAX_TOTAL_BYTES
    if len(files)>MAX_MEMBERS or sum(map(len,files.values()))>MAX_TOTAL_BYTES:raise ValueError("Staging inventory exceeds bounds")
    out.mkdir(parents=True)
    archive=out/"equity-research-public-staging.zip"
    with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_STORED) as z:
        for rel,data in sorted(files.items()):
            info=zipfile.ZipInfo("equity-research/"+rel)
            info.create_system=3
            info.external_attr=0o100644<<16
            info.compress_type=zipfile.ZIP_STORED
            z.writestr(info,data)
    receipt={"revision":rev,"version":manifest["version"],"distribution":"public_research_only",
             "archive":archive.name,"archive_sha256":hashlib.sha256(archive.read_bytes()).hexdigest(),
             "members":{k:hashlib.sha256(v).hexdigest() for k,v in sorted(files.items())},
             "archive_format":"zip-stored-v1","status":"staging_only","limitations":"Not a marketplace-validated artifact. Must test exact public archive and obtain external release approvals."}
    (out/"package-receipt.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")
    return receipt

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",required=True)
    a=p.parse_args()
    try:
        print(json.dumps(build(a.out),indent=2))
        return 0
    except (ValueError,KeyError,TypeError,OSError,subprocess.CalledProcessError):
        print("Staging package blocked")
        return 2

if __name__=="__main__":
    raise SystemExit(main())
