"""Collect local dependency inventory and evaluate supplied pip-audit JSON; no network."""
import argparse
import hashlib
import importlib.metadata as md
import json
import platform
import re
from pathlib import Path

def canonical(name):return re.sub(r"[-_.]+","-",name).lower()

def read_pins(path):
    rows={}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line=line.strip()
        if not line or line.startswith("#"):continue
        m=re.fullmatch(r"([A-Za-z0-9_.-]+)==([A-Za-z0-9.!+]+)",line)
        if not m or canonical(m[1]) in rows:raise ValueError("Invalid pins")
        rows[canonical(m[1])]=m[2]
    if not rows:raise ValueError("Empty pins")
    return rows

def sbom(expected,lookup=md.metadata):
    components=[];missing=[]
    for name,version in sorted(expected.items()):
        try:meta=lookup(name)
        except md.PackageNotFoundError:meta={}
        if meta.get("Version")!=version:missing.append(name)
        components.append({"type":"library","name":name,"version":version,"bom-ref":"pkg:pypi/"+name+"@"+version,"purl":"pkg:pypi/"+name+"@"+version})
    return {"bomFormat":"CycloneDX","specVersion":"1.5","version":1,"components":components},missing

def audit(expected,data):
    if not isinstance(data,dict) or not isinstance(data.get("dependencies"),list):raise ValueError("pip-audit JSON with complete dependency inventory required")
    observed={};findings=[]
    for row in data["dependencies"]:
        name=canonical(row["name"])
        if name in observed or expected.get(name)!=row.get("version") or "skip_reason" in row or not isinstance(row.get("vulns"),list):raise ValueError("Audit missing, skipped or mismatched dependency")
        observed[name]=row["version"]
        for vuln in row["vulns"]:
            ident=vuln["id"]
            if not isinstance(ident,str) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,100}",ident):raise ValueError("Invalid advisory identifier")
            findings.append({"name":name,"version":row["version"],"id":ident})
    if observed!=expected:raise ValueError("Incomplete audit")
    return {"status":"findings_present" if findings else "no_findings_reported","findings":findings,"scope":"Supplied audit result only; freshness, source and authenticity require independent verification."}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--constraints",required=True);p.add_argument("--audit");p.add_argument("--out",required=True);a=p.parse_args()
    try:
        expected=read_pins(a.constraints);bom,missing=sbom(expected)
        result={"version":1,"constraints_sha256":hashlib.sha256(Path(a.constraints).read_bytes()).hexdigest(),"python":platform.python_version(),"platform":platform.system(),"sbom":bom,"unobserved":missing,"audit":{"status":"not_run"}}
        if a.audit:
            raw=Path(a.audit).read_bytes();result["audit"]=dict(audit(expected,json.loads(raw)),sha256=hashlib.sha256(raw).hexdigest())
        with Path(a.out).open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
        return 2 if missing or result["audit"]["status"]=="findings_present" else 0
    except (ValueError,OSError,TypeError,KeyError,AttributeError):return 2
if __name__=="__main__":raise SystemExit(main())
