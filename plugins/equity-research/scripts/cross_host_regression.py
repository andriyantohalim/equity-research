"""Compare exact-build recorded local regressions without claiming external acceptance."""
import argparse
import json
import re
from pathlib import Path
from runtime_profile import ROOT
from research import read
from guardrail_engine import digest
from golden_qualification import compare
from host_acceptance import HOSTS
from security_guard import read_json

FORMATS={"docx","xlsx","pptx","pdf","html"}

def assess(records,revision,archive_sha256):
    if not isinstance(revision,str) or not re.fullmatch(r"[0-9a-f]{40}",revision) or not isinstance(archive_sha256,str) or not re.fullmatch(r"[0-9a-f]{64}",archive_sha256):
        raise ValueError("Exact build required")
    if not isinstance(records,dict) or set(records)!=set(HOSTS):
        raise ValueError("All three host records required")
    snapshot=read(ROOT/"examples/synthetic_full.json")
    vectors=read(ROOT/"evals/golden-full-vectors.json")
    snapshot_hash=digest(snapshot)
    vector_hash=digest(vectors)
    issues={}
    output_hashes={}
    for host,row in records.items():
        errors=[]
        if row.get("revision")!=revision or row.get("archive_sha256")!=archive_sha256 or row.get("host")!=host:
            errors.append("Build/host mismatch")
        numeric=row.get("numeric",{})
        reports=row.get("reports",{})
        runtime=row.get("runtime",{})
        resilience=row.get("resilience",{})
        if (runtime.get("status")!="recorded_candidate" or runtime.get("host")!=host
            or runtime.get("revision")!=revision or runtime.get("archive_sha256")!=archive_sha256):
            errors.append("Repeated runtime evidence unavailable")
        if numeric.get("status")!="pass" or numeric.get("snapshot_sha256")!=snapshot_hash or numeric.get("vectors_sha256")!=vector_hash:
            errors.append("Numeric reference binding mismatch")
        observations=numeric.get("observations",[])
        expected=vectors["vectors"]
        if len(observations)!=len(expected):
            errors.append("Numeric observations incomplete")
        else:
            outputs={}
            try:
                for observed,v in zip(observations,expected):
                    if observed["engine"]!=v["engine"] or observed["row"]!=v["row"] or set(observed["values"])!=set(v["expected"]):
                        raise ValueError("Observation shape mismatch")
                    rows=outputs.setdefault(v["engine"],[])
                    while len(rows)<=v["row"]:rows.append({})
                    rows[v["row"]]=observed["values"]
                if compare(outputs,vectors)["status"]!="pass":errors.append("Numeric tolerance exceeded")
            except (ValueError,KeyError,TypeError,IndexError):errors.append("Numeric observations invalid")
        if (reports.get("status")!="structural_pass" or reports.get("snapshot_sha256")!=snapshot_hash
            or set(reports.get("formats",[]))!=FORMATS or reports.get("rating")!="NO_RATING"):
            errors.append("Five-format structural qualification missing")
        if resilience.get("status")!="pass" or resilience.get("synthetic") is not True or resilience.get("rating")!="NO_RATING":
            errors.append("Fault regression missing")
        output_hashes[host]=numeric.get("output_sha256")
        issues[host]=errors
    return {"status":"recorded_regression_candidate" if not any(issues.values()) else "blocked",
            "revision":revision,"archive_sha256":archive_sha256,"issues":issues,
            "output_hashes":output_hashes,"host_acceptance":"not_established",
            "publication_approval":False,"rating":"NO_RATING",
            "scope":"Numeric tolerances checked against frozen independent vectors on recorded observations. Exact whole-output hashes are diagnostic; visual review, source review and existing release gates remain mandatory."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("records","revision","archive-sha256","out"):p.add_argument("--"+key,required=True)
    a=p.parse_args()
    try:
        result=assess(read_json(a.records),a.revision,a.archive_sha256)
        with Path(a.out).open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
        return 0 if result["status"]=="recorded_regression_candidate" else 2
    except (ValueError,TypeError,KeyError,OSError,AttributeError):return 2
if __name__=="__main__":raise SystemExit(main())
