"""Exact canonical snapshot and local implementation binding, not a signed audit log."""
import json
import platform
from pathlib import Path
from guardrail_engine import digest
from audit import sha_file, reject_overwrite
from research import validate, read, write

ROOT=Path(__file__).resolve().parents[1]

def implementation():
    paths=sorted(p for folder in ("scripts","schemas","policies","templates")
                 for p in (ROOT/folder).rglob("*")
                 if p.is_file() and p.suffix in (".py",".json",".j2",".css"))
    return digest({p.relative_to(ROOT).as_posix():sha_file(p) for p in paths})

def receipt(d, *, model_id=None):
    if model_id is not None and (not isinstance(model_id,str) or not model_id.strip() or len(model_id)>200):
        raise ValueError("Invalid declared model identifier")
    if validate(d)["errors"]:
        raise ValueError("Invalid snapshot")
    return {"version":1,"snapshot_sha256":digest(d),
            "plugin_version":json.loads((ROOT/"plugin.json").read_text(encoding="utf-8"))["version"],
            "implementation_sha256":implementation(),
            "security":dict(d["security"]),"as_of":d["as_of"],
            "source_inventory_sha256":digest(d["sources"]),
            "python_version":platform.python_version(),"model_id_declared":model_id,
            "independent_review":"not_established",
            "limitations":"Hashes bind local inputs and implementation, not source truth, host execution or byte-identical rendering."}

def verify(d, record):
    if not isinstance(record,dict):
        raise ValueError("Invalid snapshot receipt")
    if record!=receipt(d,model_id=record.get("model_id_declared")):
        raise ValueError("Snapshot, environment or implementation binding mismatch")
    return True

def main():
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",required=True);p.add_argument("--out")
    p.add_argument("--model-id");p.add_argument("--verify")
    a=p.parse_args()
    if bool(a.out)==bool(a.verify):
        p.error("Select exactly one of --out or --verify")
    try:
        d=read(a.input)
        if a.verify:
            if a.model_id is not None:p.error("Model ID is declared only at creation")
            verify(d,read(a.verify))
        else:
            reject_overwrite(a.out,a.input)
            if Path(a.out).exists():raise ValueError("Receipt output already exists")
            write(a.out,receipt(d,model_id=a.model_id))
    except (ValueError,OSError,TypeError,KeyError):
        return 2
    return 0

if __name__=="__main__":raise SystemExit(main())
