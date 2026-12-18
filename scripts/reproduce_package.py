"""Build and verify two deterministic staging packages of the same clean revision."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
import zipfile
from package_public import build
from release_gate import verify_archive

def verify_reproducibility(out):
    out=Path(out).resolve()
    if out.exists():
        raise ValueError("Use a new output directory")
    # Retain no second archive; expose the first staging package and comparison record.
    first=build(out)
    a=out/first["archive"]
    verify_archive(first,a)
    with tempfile.TemporaryDirectory(prefix="equity-rebuild-") as tmp:
        folder=Path(tmp)/"second"
        second=build(folder)
        b=folder/second["archive"]
        verify_archive(second,b)
        if first!=second or a.read_bytes()!=b.read_bytes():
            raise ValueError("Rebuilt package differs")
    digest=hashlib.sha256(a.read_bytes()).hexdigest()
    if digest!=first["archive_sha256"]:
        raise ValueError("Archive digest mismatch")
    result={"version":1,"status":"reproducible_staging_only","revision":first["revision"],
            "archive_sha256":digest,"package_version":first["version"],"members":len(first["members"]),
            "scope":"Two local builds verified; no publication, licensing or marketplace approval."}
    with (out/"reproducibility.json").open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",required=True);a=p.parse_args()
    try:print(json.dumps(verify_reproducibility(a.out),indent=2))
    except (ValueError,KeyError,TypeError,OSError,zipfile.BadZipFile):return 2
    return 0
if __name__=="__main__":raise SystemExit(main())
