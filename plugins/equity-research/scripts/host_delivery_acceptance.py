"""Validate recorded installed-host delivery evidence against actual local artifacts."""
import argparse
import json
import re
from pathlib import Path
from qualified_report import verify_delivery
from runtime_profile import ROOT
from host_capabilities import HOSTS
from research import read

def assess(source,folder,request,observation,*,pending=None,reply=None,fmt="pdf",evidence=None):
    keys={"host","app_version","model","plugin_version","revision","archive_sha256","trace_sha256","reviewer","trace_reference"}
    if not isinstance(observation,dict) or set(observation)!=keys or observation["host"] not in HOSTS:
        raise ValueError("Explicit observed host record required")
    if any(not isinstance(observation[k],str) or not observation[k].strip() for k in keys):
        raise ValueError("Incomplete host record")
    if not re.fullmatch(r"[0-9a-f]{40}",observation["revision"]) or any(not re.fullmatch(r"[0-9a-f]{64}",observation[k]) for k in ("archive_sha256","trace_sha256")):
        raise ValueError("Exact build and trace digest required")
    if observation["plugin_version"]!=read(ROOT/"plugin.json")["version"]:
        raise ValueError("Installed version mismatch")
    verified=verify_delivery(source,folder,request,pending=pending,reply=reply,fmt=fmt,evidence=evidence)
    return {"status":"recorded_delivery_candidate","host":observation["host"],
            "revision":observation["revision"],"archive_sha256":observation["archive_sha256"],
            "trace_sha256":observation["trace_sha256"],"verification":verified,
            "host_acceptance":"not_established","publication_approval":False,
            "scope":"Local artifact verification and caller-recorded host metadata only; independently inspect original trace and exact archive."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("input","directory","configuration","observation","out"):p.add_argument("--"+k,required=True)
    for k in ("pending","reply","evidence"):p.add_argument("--"+k)
    p.add_argument("--format",default="pdf");a=p.parse_args()
    try:
        result=assess(a.input,a.directory,read(a.configuration),read(a.observation),pending=read(a.pending) if a.pending else None,reply=read(a.reply) if a.reply else None,fmt=a.format,evidence=read(a.evidence) if a.evidence else None)
        with Path(a.out).open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
        return 0
    except (OSError,ValueError,KeyError,TypeError,AttributeError,ImportError):return 2
if __name__=="__main__":raise SystemExit(main())
