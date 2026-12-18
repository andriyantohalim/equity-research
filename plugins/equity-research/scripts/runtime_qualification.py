"""Offline execution probes; never grants host access or publication authority."""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from runtime_profile import ROOT,doctor
from installation_diagnostics import diagnose

def invoke(script,args,work,timeout=120):
    env={k:v for k,v in os.environ.items() if not k.startswith("PYTHON") and k not in ("EQUITY_RESEARCH_REVIEW_PUBLIC_KEY","EQUITY_RESEARCH_REVIEW_PUBLIC_KEY_SHA256")}
    env.update({"MPLBACKEND":"Agg","MPLCONFIGDIR":str(work/"mplconfig")})
    return subprocess.run([sys.executable,"-E","-s",str(ROOT/"scripts"/script),*map(str,args)],
                          cwd=work,env=env,capture_output=True,text=True,timeout=timeout,check=False)

def qualify(*,exports=False,probe=doctor,diagnostics=diagnose,execute=invoke):
    runtime=probe()
    full=runtime["profile"] in ("full","dev")
    result={**runtime,"execution":{"fundamentals":"not_checked","exports":"not_checked"},
            "core_qualified":False,"export_qualified":False,"host_acceptance":"not_established"}
    try:
        package=diagnostics()["status"]
        result["package_integrity"]=package
        if package=="blocked" or not runtime["supported_python"] or not runtime["package_available"]:
            return result
        with tempfile.TemporaryDirectory(prefix="equity-qualify-") as temp:
            work=Path(temp)
            fixture=ROOT/"examples/synthetic.json"
            if json.loads(fixture.read_text(encoding="utf-8")).get("synthetic") is not True:
                raise ValueError("Expected synthetic fixture")
            outputs=[work/"first.json",work/"second.json"]
            for output in outputs:
                run=execute("research.py",["fundamentals","--input",fixture,"--out",output],work)
                if run.returncode!=0:
                    raise ValueError("Fundamentals failed")
            data=json.loads(outputs[0].read_text(encoding="utf-8"))
            if (data.get("synthetic") is not True or data["validation"]["errors"] or
                    data["data"][0]["fcf"]!=130 or data["data"][0]["gross_margin"]!=0.5 or
                    outputs[0].read_bytes()!=outputs[1].read_bytes()):
                raise ValueError("Synthetic invariant failed")
            result["execution"]["fundamentals"]="pass"
            result["fundamentals_sha256"]=hashlib.sha256(outputs[0].read_bytes()).hexdigest()
            result["core_qualified"]=full
            if exports and full:
                result["execution"]["exports"]="fail"
                out=work/"reports"
                rendered=execute("research.py",["report","--input",fixture,"--out",out,"--formats","docx,xlsx,pptx,pdf,html"],work,timeout=300)
                if rendered.returncode!=0:
                    return result
                verified=execute("verify_reports.py",["--directory",out],work,timeout=120)
                if verified.returncode==0:
                    evidence=json.loads(verified.stdout)
                    if evidence.get("status")=="pass" and evidence.get("rating")=="NO_RATING" and set(evidence.get("formats",[]))=={"docx","xlsx","pptx","pdf","html"}:
                        result["execution"]["exports"]="pass"
                        result["export_qualified"]=True
    except (OSError,ValueError,KeyError,IndexError,TypeError,subprocess.SubprocessError):
        if result["execution"]["fundamentals"]!="pass":
            result["execution"]["fundamentals"]="fail"
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--exports",action="store_true")
    a=p.parse_args()
    result=qualify(exports=a.exports)
    print(json.dumps(result,indent=2))
    return 0 if result["core_qualified"] and (not a.exports or result["export_qualified"]) else 2

if __name__=="__main__":raise SystemExit(main())
