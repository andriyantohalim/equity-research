"""Qualify five report formats on a full synthetic dataset using real bundled renderers."""
import argparse
import json
from pathlib import Path
from runtime_profile import ROOT
from execution_receipt import run_research,verify
from verify_reports import verify_directory
from research import read
from guardrail_engine import digest

FORMATS={"docx","xlsx","pptx","pdf","html"}

def qualify_reports(destination):
    fixture=ROOT/"examples/synthetic_full.json"
    snapshot=read(fixture)
    if snapshot.get("synthetic") is not True or len(snapshot["prices"])<451:
        raise ValueError("Full synthetic fixture required")
    destination=Path(destination)
    record=run_research("report",fixture,destination,formats="docx,xlsx,pptx,pdf,html")
    result={"status":"blocked","snapshot_sha256":digest(snapshot),"formats":[],
            "visual_review":"not_run","spreadsheet_recalculation":"not_run",
            "host_acceptance":"not_established","rating":"NO_RATING"}
    if record["status"]=="completed":
        binding=verify(destination,fixture)
        verification=verify_directory(destination/"artifacts")
        if binding["status"]=="hashes_match" and verification["status"]=="pass" and set(verification["formats"])==FORMATS and verification["rating"]=="NO_RATING":
            result.update(status="structural_pass",formats=verification["formats"],
                          execution_receipt_sha256=digest(record),model_sha256=verification["model_sha256"])
    with (destination/"report-qualification.json").open("x",encoding="utf-8") as f:
        json.dump(result,f,indent=2)
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--out",required=True);a=p.parse_args()
    try:
        result=qualify_reports(a.out)
        print(json.dumps(result,indent=2))
        return 0 if result["status"]=="structural_pass" else 2
    except (OSError,ValueError,KeyError,TypeError,ImportError):return 2
if __name__=="__main__":raise SystemExit(main())
