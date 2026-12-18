"""Run the canonical offline qualification plan for CI and local development."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from time import perf_counter
from qualification_manifest import checks,fingerprint,complete
ROOT=Path(__file__).resolve().parents[1]
# unittest announces skips only in its summary line: "OK (skipped=1)" or
# "FAILED (failures=1, skipped=2)". Per-test verbose lines use "skipped 'why'".
SKIP_SUMMARY=re.compile(r"^(?:OK|FAILED)\b[^\n]*\bskipped=\d+")


def skipped_summary(stderr):
    return any(SKIP_SUMMARY.match(line.strip()) for line in stderr.splitlines())


def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT,text=True).strip()

def execute(spec,work,env):
    argv=[sys.executable if x=="@python" else str(work)+x[5:] if x.startswith("@work") else x for x in spec["command"]]
    start=perf_counter();code=None;stdout="";stderr=""
    try:
        proc=subprocess.run(argv,cwd=ROOT,env=env,capture_output=True,text=True,errors="replace",timeout=spec["timeout_seconds"])
        code=proc.returncode;stdout=proc.stdout;stderr=proc.stderr
        if spec["id"]=="dependency_inventory":
            print("Dependency inventory captured as digest only",flush=True)
        else:
            print(stdout,end="",flush=True);print(stderr,end="",file=sys.stderr,flush=True)
    except (OSError,subprocess.TimeoutExpired):
        print("Check could not complete: "+spec["id"],file=sys.stderr,flush=True)
    skipped=skipped_summary(stderr)
    return {"id":spec["id"],"command":spec["command"],"exit_code":code,
            "status":"pass" if code==spec["expected_exit"] and not skipped else "fail",
            "skipped":skipped,"seconds":perf_counter()-start,
            "stdout_sha256":hashlib.sha256(stdout.encode()).hexdigest(),"stderr_sha256":hashlib.sha256(stderr.encode()).hexdigest()}

def run(out):
    out=Path(out).resolve()
    if out==ROOT or ROOT in out.parents:raise ValueError("Fresh output outside checkout required")
    revision=git("rev-parse","HEAD");clean=not git("status","--porcelain","--untracked-files=normal")
    out.mkdir(parents=True,exist_ok=False)
    version=".".join(map(str,sys.version_info[:2]))
    if version not in ("3.11","3.12"):raise ValueError("Supported Python required")
    env={k:v for k,v in os.environ.items() if not k.startswith("PYTHON") and k not in ("EQUITY_RESEARCH_REVIEW_PUBLIC_KEY","EQUITY_RESEARCH_REVIEW_PUBLIC_KEY_SHA256")}
    env.update(MPLBACKEND="Agg",MPLCONFIGDIR=str(out/"mplconfig"),PYTHONNOUSERSITE="1",COVERAGE_FILE=str(out/".coverage"))
    from coverage_configuration import configure
    env["COVERAGE_RCFILE"]=str(configure(out,ROOT/"plugins/equity-research/scripts"))
    rows=[]
    for spec in checks(version):
        print(("::group::" if os.environ.get("GITHUB_ACTIONS")=="true" else "Qualification: ")+spec["id"],flush=True)
        rows.append(execute(spec,out,env))
        if os.environ.get("GITHUB_ACTIONS")=="true":print("::endgroup::",flush=True)
        # Keep evidence of failed checks. Dependent checks may also fail; never turn
        # an unexecuted command into a pass.
    result={"version":2,"revision":revision,"python":sys.version.split()[0],"created_at":dt.datetime.now(dt.timezone.utc).isoformat(),
            "clean_checkout":clean and not git("status","--porcelain","--untracked-files=normal") and git("rev-parse","HEAD")==revision,
            "manifest_sha256":fingerprint(version),"checks":rows,"scope":"Offline synthetic qualification only; no installed-host acceptance."}
    from release_evidence import RETAINED
    result["evidence_files"]={name:hashlib.sha256((out/name).read_bytes()).hexdigest() for name in RETAINED if (out/name).is_file()}
    result["status"]="pass" if result["clean_checkout"] and complete(result) and set(result["evidence_files"])==set(RETAINED) else "fail"
    (out/"regression.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--out",required=True);a=p.parse_args()
    try:
        result=run(a.out);print(result["status"],result["revision"]);return 0 if result["status"]=="pass" else 2
    except (OSError,ValueError,subprocess.SubprocessError):return 2
if __name__=="__main__":raise SystemExit(main())
