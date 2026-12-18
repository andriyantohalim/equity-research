"""Verify an independently approved local wheel inventory; never download or install."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from dependency_lock import pins,canonical
from runtime_profile import ROOT

def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()

def verify(folder,manifest,expected):
    folder=Path(folder)
    if folder.is_symlink() or not folder.is_dir():raise ValueError("Trusted wheel directory required")
    if not isinstance(manifest,dict) or set(manifest)!={"version","wheels"} or manifest["version"]!=1 or not isinstance(manifest["wheels"],list):raise ValueError("Invalid wheel manifest")
    observed={}
    for row in manifest["wheels"]:
        if not isinstance(row,dict) or set(row)!={"filename","sha256"}:raise ValueError("Invalid wheel entry")
        name=row["filename"]
        if not isinstance(name,str) or not re.fullmatch(r"[A-Za-z0-9_.+!-]+\.whl",name) or not re.fullmatch(r"[0-9a-f]{64}",row["sha256"]):raise ValueError("Invalid wheel filename or hash")
        parts=name[:-4].split("-")
        if len(parts) not in (5,6):raise ValueError("Invalid wheel name")
        package,version=canonical(parts[0]),parts[1]
        if expected.get(package)!=version or package in observed:raise ValueError("Unexpected or duplicate wheel")
        path=folder/name
        if path.is_symlink() or not path.is_file() or sha(path)!=row["sha256"]:raise ValueError("Wheel content mismatch")
        observed[package]=(name,row["sha256"])
    if set(observed)!=set(expected) or {x.name for x in folder.iterdir()}!={x[0] for x in observed.values()}:raise ValueError("Wheel inventory incomplete or unexpected files")
    return "".join(f"{name}=={expected[name]} --hash=sha256:{observed[name][1]}\n" for name in sorted(expected))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("wheelhouse","manifest","manifest-sha256","constraints","out"):p.add_argument("--"+name,required=True)
    a=p.parse_args()
    try:
        source=Path(a.manifest);raw=source.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=a.manifest_sha256:raise ValueError("Independent manifest digest required")
        lock=verify(a.wheelhouse,json.loads(raw),pins(a.constraints))
        out=Path(a.out).resolve()
        if out==ROOT or ROOT in out.parents:raise ValueError("External output required")
        with out.open("x",encoding="utf-8") as f:f.write(lock)
        print("Verified wheel bytes; compatibility and provenance require independent review.")
        return 0
    except (ValueError,OSError,TypeError,KeyError):return 2
if __name__=="__main__":raise SystemExit(main())
