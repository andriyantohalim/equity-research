"""Reopen a completed report directory, verify hashes and exported content."""
import argparse
import json
from pathlib import Path
from audit import sha_file
from guardrail_engine import digest
from output_guard import verify_export
from report_quality import inspect_artifact, inspect_chart
from security_guard import read_json

FORMATS={"docx","xlsx","pptx","pdf","html"}

def verify_directory(root,required=FORMATS):
    root=Path(root).resolve()
    model=read_json(root/"report-model.json")
    audit=read_json(root/"research-audit.json")
    if digest(model)!=audit["model_sha256"] or model["rating"]!=audit["rating"] or model["policy_sha256"]!=audit["policy_sha256"]:
        raise ValueError("Audit/model binding mismatch")
    seen=set()
    formats=set()
    for row in audit["artifacts"]:
        rel=Path(row["path"])
        target=root/rel
        if rel.is_absolute() or ".." in rel.parts or rel.as_posix() in seen or target.is_symlink() or not target.resolve().is_relative_to(root):
            raise ValueError("Unsafe or duplicate artifact path")
        seen.add(rel.as_posix())
        if not target.is_file() or target.stat().st_size!=row["bytes"] or sha_file(target)!=row["sha256"]:
            raise ValueError("Artifact hash or size mismatch")
        if rel.name.startswith("research.") and rel.suffix[1:] in FORMATS:
            fmt=rel.suffix[1:]
            verify_export(target,fmt,model)
            inspect_artifact(target,fmt)
            formats.add(fmt)
        elif rel.suffix==".png":
            inspect_chart(target)
    if not set(required)<=formats or "report-model.json" not in seen:
        raise ValueError("Missing required exports")
    return {"status":"pass","formats":sorted(formats),"rating":model["rating"],"model_sha256":audit["model_sha256"],
            "limitations":"Structural content and hash checks only; independent review, rendered layout and external recalculation are separate."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory",required=True)
    a=p.parse_args()
    try:
        print(json.dumps(verify_directory(a.directory),indent=2))
        return 0
    except (ValueError,KeyError,TypeError,AttributeError,OSError,ImportError,OverflowError):
        print("Report verification blocked")
        return 2

if __name__=="__main__":
    raise SystemExit(main())
