"""Prepare a local rollback rehearsal plan; no installation, ref updates or publication."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import zipfile
from release_gate import verify_archive,read,is_sha

def binding(receipt,archive):
    rev=receipt["revision"]
    if not isinstance(rev,str) or not re.fullmatch(r"[0-9a-f]{40}",rev):
        raise ValueError("Exact revision required")
    sha=hashlib.sha256(Path(archive).read_bytes()).hexdigest()
    if receipt.get("archive_sha256")!=sha or receipt.get("distribution")!="public_research_only":
        raise ValueError("Archive does not match research-only receipt")
    verify_archive(receipt,archive)
    return {"revision":rev,"archive_sha256":sha,"version":receipt["version"]}

def plan(candidate,archive,previous=None):
    current=binding(candidate,archive)
    fallback=None
    if previous is not None:
        receipt,prior_archive,approval=previous
        fallback=binding(receipt,prior_archive)
        if fallback["archive_sha256"]==current["archive_sha256"] or fallback["revision"]==current["revision"]:
            raise ValueError("Rollback must use a different reviewed revision")
        if (approval.get("revision")!=fallback["revision"] or approval.get("archive_sha256")!=fallback["archive_sha256"]
                or approval.get("status")!="owner_approved_distribution" or not is_sha(approval.get("decision_sha256"))
                or not isinstance(approval.get("owner"),str) or not approval["owner"].strip()):
            raise ValueError("Previous distribution approval record required")
    return {"version":1,"status":"rehearsal_required","candidate":current,
            "fallback":fallback,"strategy":"disable_and_restore_reviewed_package" if fallback else "disable_without_downgrade",
            "steps":["Stop affected distribution and disable affected installs using host controls.",
                     "Preserve incident and revision evidence privately; do not expose credentials or user data.",
                     "Verify the affected build and notify the approved maintainer.",
                     "Restore only a previously approved exact archive after current owner review." if fallback else "No approved fallback supplied; remain disabled until a corrected candidate is qualified.",
                     "Repeat fresh host smoke, policy checks and affected regression cases before restoring service."],
            "scope":"Recorded approval binding only; not an authenticated approval or performed rollback. No host or Git changes."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("receipt","archive","out"):p.add_argument("--"+k,required=True)
    for k in ("previous-receipt","previous-archive","previous-approval"):p.add_argument("--"+k)
    a=p.parse_args()
    prior=(a.previous_receipt,a.previous_archive,a.previous_approval)
    if any(prior) and not all(prior):p.error("Supply all previous-build inputs or none")
    try:
        result=plan(read(a.receipt),a.archive,(read(prior[0]),prior[1],read(prior[2])) if all(prior) else None)
        with Path(a.out).open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
        print(result["strategy"])
        return 0
    except (ValueError,KeyError,TypeError,AttributeError,OSError,zipfile.BadZipFile):return 2
if __name__=="__main__":raise SystemExit(main())
