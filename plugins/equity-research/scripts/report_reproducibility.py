"""Repeat actual fictional five-format rendering in separate subprocesses.

Only document bytes are compared; audit creation time and output paths remain truthful.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from runtime_profile import ROOT
from research import read
from report_model import RESEARCH_NOTICE
from thesis import DISCLAIMER

FORMATS=("pdf","docx","xlsx","pptx","html")

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def invoke(args,work):
    env={k:v for k,v in os.environ.items() if not k.startswith("PYTHON") and k!="EQUITY_RESEARCH_REVIEW_PUBLIC_KEY"}
    env.update(MPLBACKEND="Agg",MPLCONFIGDIR=str(work/"mplconfig"),TZ="UTC")
    return subprocess.run([sys.executable,"-E","-s",*map(str,args)],cwd=ROOT,env=env,capture_output=True,text=True,timeout=600,check=False)

def assess(*,run=invoke):
    fixture=ROOT/"examples/synthetic.json"
    if read(fixture).get("synthetic") is not True:raise ValueError("Fictional fixture required")
    outcomes={}
    with tempfile.TemporaryDirectory(prefix="equity-reproduction-") as tmp:
        work=Path(tmp)
        for mode in ("diagnostic","scoped"):
            dirs=[]
            for i in range(2):
                out=work/(mode+str(i));dirs.append(out)
                if mode=="diagnostic":
                    a=run([ROOT/"scripts/research.py","report","--input",fixture,"--out",out,"--formats",",".join(FORMATS)],work)
                    if a.returncode!=0:raise ValueError("Diagnostic renderer failed")
                    b=run([ROOT/"scripts/verify_reports.py","--directory",out],work)
                    if b.returncode!=0 or json.loads(b.stdout).get("status")!="pass":raise ValueError("Diagnostic verification failed")
                else:
                    a=run([ROOT/"scripts/report_reproducibility.py","--scoped-worker",str(out)],work)
                    if a.returncode!=0:raise ValueError("Scoped renderer or verification failed")
            outcomes[mode]={fmt:{"first":sha(dirs[0]/("research."+fmt)),
                                 "second":sha(dirs[1]/("research."+fmt))} for fmt in FORMATS}
            for row in outcomes[mode].values():row["match"]=row["first"]==row["second"]
    return {"status":"pass" if all(row["match"] for mode in outcomes.values() for row in mode.values()) else "blocked",
            "fixture_sha256":sha(fixture),"python":sys.version.split()[0],"formats":outcomes,
            "scope":"Same pinned environment only. Independently reopened fictional documents; no visual approval or independent market verification."}

def scoped_worker(out):
    from scoped_export import export,verify
    from qualified_exhibits import render,text_with_exhibits
    out=Path(out);out.mkdir()
    chart=[{"metric":"gross_margin","title":"Gross margin","unit":"ratio","points":[{"period":"2024-12-31","value":.4,"source_id":"fixture"},{"period":"2025-12-31","value":.5,"source_id":"fixture"}]}]
    text=text_with_exhibits("# Synthetic example\n\n## Research conclusion\n\n"+RESEARCH_NOTICE+"\n\n## Disclaimer\n\n"+DISCLAIMER+"\n",chart)
    images=render(chart)
    for fmt in FORMATS:
        path=out/("research."+fmt);export(text,path,fmt,images);verify(text,path,fmt,images)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out");p.add_argument("--scoped-worker");a=p.parse_args()
    try:
        if a.scoped_worker:
            scoped_worker(a.scoped_worker);return 0
        if not a.out:raise ValueError("Fresh receipt required")
        result=assess()
        with Path(a.out).open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
        print(json.dumps(result,indent=2));return 0 if result["status"]=="pass" else 2
    except (ValueError,OSError,KeyError,TypeError,ImportError,subprocess.SubprocessError):
        print(json.dumps({"status":"blocked"}));return 2
if __name__=="__main__":raise SystemExit(main())
