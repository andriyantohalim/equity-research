"""Hash-bound, redacted local audit records. Not an immutable remote audit log."""
import datetime as dt
import hashlib
from pathlib import Path
from guardrail_engine import digest

def reject_overwrite(output,*inputs):
    target=Path(output).resolve()
    for source in inputs:
        if source is not None and target==Path(source).resolve():
            raise ValueError("Output must not overwrite input")

def sha_file(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):
            h.update(block)
    return h.hexdigest()

def hashes(d,ledger):
    return {"snapshot_sha256":digest(d),"ledger_sha256":digest(ledger) if ledger is not None else None}

def decision_audit(d,ledger,decision):
    return {"version":1,"created_at":dt.datetime.now(dt.timezone.utc).isoformat(),**hashes(d,ledger),
            "policy_sha256":decision["policy_hash"],"publication_status":decision["status"],"rating":decision["rating"],
            "checks":[{"id":x["id"],"status":x["status"],"issue_count":len(x["issues"])} for x in decision["checks"]]}

def report_audit(d,ledger,model,out,artifacts):
    base=Path(out).resolve()
    records=[]
    for item in artifacts:
        f=Path(item).resolve()
        relative=f.relative_to(base)
        if not f.is_file():
            raise ValueError("Missing generated artifact")
        records.append({"path":relative.as_posix(),"sha256":sha_file(f),"bytes":f.stat().st_size})
    from report_theme import THEME_VERSION
    from report_templates import ROOT as template_root
    template_hashes={f.name:sha_file(f) for f in sorted(template_root.iterdir()) if f.is_file()}
    from snapshot_receipt import receipt
    return {"version":1,"created_at":dt.datetime.now(dt.timezone.utc).isoformat(),**hashes(d,ledger),
            "reproducibility":receipt(d),
            "theme_version":THEME_VERSION,"template_sha256":template_hashes,
            "model_sha256":digest(model),"policy_sha256":model["policy_sha256"],"rating":model["rating"],
            "publication_status":model["publication_status"],
            "checks":[{"id":x["id"],"status":x["status"],"issue_count":len(x["issues"])} for x in model["guardrails"]],
            "artifacts":records,"limitations":"Hashes detect changes; local files are not a tamper-proof log. Evidence verification and visual inspection remain separate."}
