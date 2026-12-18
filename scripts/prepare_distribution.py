"""Prepare an approved, history-free marketplace snapshot locally; never publish."""
import argparse
import json
from pathlib import Path
import subprocess
import zipfile

from release_gate import assess,read

ROOT=Path(__file__).resolve().parents[1]

def prepare(record,receipt,regression,benchmark,hosts,archive,out,license_path,privacy_path,*,qualification_runs=None):
    decision=assess(record,receipt,regression,benchmark,hosts,archive,qualification_runs=qualification_runs)
    if decision["status"]!="ready_for_manual_release_review":
        raise ValueError("Release evidence is incomplete")
    revision=receipt["revision"]
    # Catalogs must come from the same reviewed commit, not a mutable checkout.
    catalogs={}
    for name in (".agents/plugins/marketplace.json",".github/plugin/marketplace.json"):
        data=subprocess.check_output(["git","-C",str(ROOT),"show",revision+":"+name])
        entry=next(x for x in json.loads(data)["plugins"] if x["name"]=="equity-research")
        source=entry["source"]
        if isinstance(source,dict):
            source=source["path"]
        if source!="./plugins/equity-research" or entry.get("version",receipt["version"])!=receipt["version"]:
            raise ValueError("Catalog does not match release")
        catalogs[name]=data
    notices={"LICENSE":Path(license_path).read_bytes(),"PRIVACY.md":Path(privacy_path).read_bytes()}
    if any(not data.strip() for data in notices.values()):
        raise ValueError("Owner-approved license and privacy notice required")
    # Bind separately supplied public notices to exact owner/reviewer evidence.
    import hashlib
    for key,filename in (("data_and_software_licensing","LICENSE"),("privacy_and_security_review","PRIVACY.md")):
        if record["checks"][key].get("document_sha256")!=hashlib.sha256(notices[filename]).hexdigest():
            raise ValueError("Approved notice hash missing or mismatched: "+filename)
    out=Path(out)
    out.mkdir(parents=True,exist_ok=False)
    with zipfile.ZipFile(archive) as z:
        for member in z.namelist():
            target=out/"plugins"/member
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(z.read(member))
    for name,data in {**catalogs,**notices}.items():
        target=out/name
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(data)
    (out/"release-receipt.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
    return out

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("record","receipt","regression","benchmark","hosts","archive","out","license","privacy","python311","python312"):
        parser.add_argument("--"+key,required=True)
    args=parser.parse_args()
    try:
        prepare(*(read(getattr(args,k)) for k in ("record","receipt","regression","benchmark","hosts")),args.archive,args.out,args.license,args.privacy,qualification_runs={"3.11":args.python311,"3.12":args.python312})
        print("Local distribution snapshot prepared; no publishing performed")
        return 0
    except (ValueError,KeyError,TypeError,OSError,subprocess.CalledProcessError,zipfile.BadZipFile):
        print("Distribution staging blocked")
        return 2

if __name__=="__main__":
    raise SystemExit(main())
