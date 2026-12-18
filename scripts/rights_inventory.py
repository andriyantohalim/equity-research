"""Create a review inventory of staged members and tested dependency versions."""
import argparse
import hashlib
import importlib.metadata as md
import json
from pathlib import Path
import re
import zipfile
from release_gate import verify_archive,read

ROOT=Path(__file__).resolve().parents[1]
PKG=ROOT/"plugins/equity-research"

def normalized(name):
    return re.sub(r"[-_.]+","-",name).lower()

def constraints(path):
    rows={}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line=line.strip()
        if not line or line.startswith("#"):continue
        m=re.fullmatch(r"([A-Za-z0-9_.-]+)==([A-Za-z0-9.!+]+)",line)
        if not m or normalized(m[1]) in rows:raise ValueError("Invalid exact constraints")
        rows[normalized(m[1])]=m[2]
    if not rows:raise ValueError("Empty constraints")
    return rows

def dependency_rows(pins,lookup=md.metadata):
    rows=[]
    for name,version in sorted(pins.items()):
        try:meta=lookup(name)
        except md.PackageNotFoundError:meta={}
        match=meta.get("Version")==version
        rows.append({"name":name,"version":version,
                     "metadata_status":"observed_matching_version" if match else "not_observed",
                     "license_expression":meta.get("License-Expression") if match else None,
                     "license_field":meta.get("License") if match else None,
                     "rights_review":"unreviewed"})
    return rows

def inventory(receipt,archive,*,root=PKG,lookup=md.metadata):
    digest=hashlib.sha256(Path(archive).read_bytes()).hexdigest()
    if digest!=receipt["archive_sha256"]:raise ValueError("Archive digest mismatch")
    verify_archive(receipt,archive)
    root=Path(root)
    deps={}
    for py in ("3.11","3.12"):
        path=root/"constraints"/f"runtime-{py}.txt"
        digest_pin=hashlib.sha256(path.read_bytes()).hexdigest()
        if receipt["members"].get("constraints/runtime-"+py+".txt")!=digest_pin:raise ValueError("Runtime constraints differ from staged archive")
        deps[py]={"constraints_sha256":digest_pin,"packages":dependency_rows(constraints(path),lookup)}
    return {"version":1,"revision":receipt["revision"],"archive_sha256":digest,
            "status":"rights_review_required",
            "members":[{"path":k,"sha256":v,"rights_review":"unreviewed"} for k,v in sorted(receipt["members"].items())],
            "dependencies":deps,"owner_license":"not_approved",
            "scope":"Inventory only; package metadata is not proof of licensing or redistribution rights. Constraint files are local inputs; verify them against the candidate revision."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("receipt","archive","out"):p.add_argument("--"+k,required=True)
    a=p.parse_args()
    try:
        result=inventory(read(a.receipt),a.archive)
        with Path(a.out).open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
        print(result["status"])
        return 0
    except (ValueError,KeyError,TypeError,OSError,zipfile.BadZipFile):return 2
if __name__=="__main__":raise SystemExit(main())
