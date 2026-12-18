"""Validate exact CI dependency pins against the installed environment."""
import argparse
import importlib.metadata
import re
from pathlib import Path

def canonical(name):return re.sub(r"[-_.]+","-",name).lower()

def pins(path):
    result={}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line=line.strip()
        if not line or line.startswith("#"):continue
        m=re.fullmatch(r"([A-Za-z0-9_.-]+)==([A-Za-z0-9.!+]+)",line)
        if not m:raise ValueError("Expected exact dependency pin")
        k=canonical(m[1])
        if k in result:raise ValueError("Duplicate dependency pin")
        result[k]=m[2]
    if not result:raise ValueError("Empty constraints")
    return result

def verify(path,lookup=importlib.metadata.version):
    errors=[]
    for name,version in pins(path).items():
        try:actual=lookup(name)
        except importlib.metadata.PackageNotFoundError:actual=None
        if actual!=version:errors.append(f"{name}: expected {version}, observed {actual}")
    return errors

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--constraints",required=True);a=p.parse_args()
    try:errors=verify(a.constraints)
    except (ValueError,OSError):return 2
    for e in errors:print(e)
    if not errors:print("Exact dependency constraints verified")
    return 2 if errors else 0

if __name__=="__main__":raise SystemExit(main())
