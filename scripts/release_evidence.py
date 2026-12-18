"""Recompute local qualification evidence for the exact staging archive; no approvals."""
import argparse
import hashlib
import json
import sys
from pathlib import Path
from qualification_manifest import complete
from release_gate import verify_archive
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"plugins/equity-research/scripts"))
from coverage_gate import assess as coverage_assess

RETAINED=("coverage.json","package/package-receipt.json","package/reproducibility.json","report-reproducibility.json","performance-budget.json","dependency-evidence.json","golden-full.json","resilience.json")

def read_bound(folder,name):
    target=folder/name
    if target.is_symlink() or not target.is_file() or not target.resolve().is_relative_to(folder.resolve()) or target.stat().st_size>20_000_000:raise ValueError("Missing or unsafe evidence")
    raw=target.read_bytes()
    return json.loads(raw),hashlib.sha256(raw).hexdigest()

def collect(receipt,archive,run_dirs):
    verify_archive(receipt,archive)
    digest=hashlib.sha256(Path(archive).read_bytes()).hexdigest()
    if digest!=receipt["archive_sha256"]:raise ValueError("Staging archive mismatch")
    if set(run_dirs)!={"3.11","3.12"}:raise ValueError("Both Python environments required")
    rows={};blocked=[]
    for version,folder in sorted(run_dirs.items()):
        folder=Path(folder)
        record,record_sha=read_bound(folder,"regression.json")
        if record["revision"]!=receipt["revision"] or ".".join(record["python"].split(".")[:2])!=version or record.get("clean_checkout") is not True or record.get("status")!="pass" or not complete(record):raise ValueError("Regression evidence does not match candidate")
        data={}
        for name in RETAINED:
            value,h=read_bound(folder,name)
            if record.get("evidence_files",{}).get(name)!=h:raise ValueError("Regression evidence hash mismatch")
            data[name]=(value,h)
        if data["package/package-receipt.json"][0]!=receipt:raise ValueError("Qualification staged a different archive")
        reproduction=data["package/reproducibility.json"][0]
        if reproduction.get("status")!="reproducible_staging_only" or reproduction.get("archive_sha256")!=digest or reproduction.get("revision")!=receipt["revision"]:raise ValueError("Archive reproduction not established")
        coverage=coverage_assess(data["coverage.json"][0])
        values={**coverage["measured"],"critical_branches":coverage["critical_branch_coverage"],"evidence_sha256":data["coverage.json"][1]}
        if coverage["release_status"]!="targets_met":blocked.append("production coverage "+version)
        for name in ("report-reproducibility.json","performance-budget.json","golden-full.json","resilience.json"):
            if data[name][0].get("status")!="pass":blocked.append(name+" "+version)
        dep=data["dependency-evidence.json"][0]
        if dep.get("unobserved")!=[]:blocked.append("dependency inventory "+version)
        rows[version]={"coverage":values,"regression_sha256":record_sha,"evidence_files":{name:h for name,(_,h) in data.items()}}
    return {"version":1,"revision":receipt["revision"],"archive_sha256":digest,"status":"blocked" if blocked else "local_targets_met","blocked":blocked,"environments":rows,"scope":"Recomputed local evidence only; unsigned and not independent source review or distribution approval."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("receipt","archive","python311","python312","out"):p.add_argument("--"+name,required=True)
    a=p.parse_args()
    try:
        result=collect(json.loads(Path(a.receipt).read_text(encoding="utf-8")),a.archive,{"3.11":a.python311,"3.12":a.python312})
        with Path(a.out).open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
        return 0 if result["status"]=="local_targets_met" else 2
    except (ValueError,OSError,KeyError,TypeError,AttributeError):return 2
if __name__=="__main__":raise SystemExit(main())
