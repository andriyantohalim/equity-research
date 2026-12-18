"""Hash-bound chart provenance captured directly from the plotted data selection."""
from dataclasses import asdict
from pathlib import Path
import json
from audit import sha_file
from guardrail_engine import digest
from chart_registry import spec

def record(path,snapshot,source_ids):
    ids=sorted(set(source_ids))
    if not ids or not set(ids) <= {r["id"] for r in snapshot["sources"]}:
        raise ValueError("Chart has missing or unknown source evidence")
    return {**asdict(spec(Path(path).name)), "file":Path(path).name,
            "sha256":sha_file(path),"source_ids":ids}

def manifest(snapshot,records):
    return {"version":1,"snapshot_sha256":digest(snapshot),"charts":records}

def sources(path,snapshot):
    path=Path(path)
    data=json.loads((path.parent/"chart-manifest.json").read_text(encoding="utf-8"))
    if data["snapshot_sha256"]!=digest(snapshot):
        raise ValueError("Chart snapshot mismatch")
    rows=[r for r in data["charts"] if r["file"]==path.name]
    if len(rows)!=1 or rows[0]!=record(path,snapshot,rows[0]["source_ids"]):
        raise ValueError("Chart provenance mismatch")
    return rows[0]["source_ids"]
