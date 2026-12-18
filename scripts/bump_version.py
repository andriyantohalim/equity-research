"""Prepare synchronized patch-version changes locally; no Git or publication mutations."""
import argparse
import json
import re
from pathlib import Path
from sync_documentation import ROOT,DOCS,START,END,metadata

P="plugins/equity-research/"
MANIFESTS=(P+"plugin.json",P+".codex-plugin/plugin.json",".github/plugin/marketplace.json",".agents/plugins/marketplace.json")

def parts(value):
    if not isinstance(value,str) or not re.fullmatch(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)",value):raise ValueError("Canonical version required")
    return tuple(map(int,value.split(".")))

def plan(root,new):
    root=Path(root);updated={}
    records={name:json.loads((root/name).read_text(encoding="utf-8")) for name in MANIFESTS}
    current=records[MANIFESTS[0]]["version"]
    major,minor,patch=parts(current)
    if parts(new)!=(major,minor,patch+1):raise ValueError("Exactly one patch increment required")
    for name,doc in records.items():
        target=doc if name.startswith(P) else next(x for x in doc["plugins"] if x["name"]=="equity-research")
        if target["name"]!="equity-research":raise ValueError("Wrong package identity")
        if "version" not in target and name==MANIFESTS[-1]:continue
        if target["version"]!=current:raise ValueError("Existing manifest drift")
        target["version"]=new
        updated[name]=json.dumps(doc,indent=2,ensure_ascii=False)+"\n"
    old=metadata(root);new_block=old.replace("**"+current+"**","**"+new+"**",1)
    for name in DOCS:
        body=(root/name).read_text(encoding="utf-8")
        if body.count(START)!=1 or body.count(END)!=1 or body.count(old)!=1:raise ValueError("Stale documentation metadata")
        updated[name]=body.replace(old,new_block)
    return updated

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--version",required=True);p.add_argument("--write",action="store_true");a=p.parse_args()
    try:
        changes=plan(ROOT,a.version)
        if a.write:
            for name,value in changes.items():(ROOT/name).write_text(value,encoding="utf-8")
        print(json.dumps({"status":"updated" if a.write else "dry_run","files":sorted(changes),"version":a.version}))
        return 0
    except (ValueError,OSError,KeyError,TypeError,StopIteration):return 2
if __name__=="__main__":raise SystemExit(main())
