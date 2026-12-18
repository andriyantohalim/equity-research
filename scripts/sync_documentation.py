"""Generate release metadata and reject stale acceptance documentation."""
import argparse
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DOCS=("README.md","tests/smoke-test.md","plugins/equity-research/evals/README.md")
START="<!-- generated:release-metadata -->"
END="<!-- /generated:release-metadata -->"

def metadata(root=ROOT):
    pkg=root/"plugins/equity-research"
    version=json.loads((pkg/"plugin.json").read_text(encoding="utf-8"))["version"]
    cases=json.loads((pkg/"evals/cases.json").read_text(encoding="utf-8"))["cases"]
    skills=list((pkg/"skills").glob("*/SKILL.md"))
    regulatory=sum(c["group"]=="regulatory" for c in cases)
    targeted=sum(c["group"]=="regulatory-entrypoint" for c in cases)
    return f"{START}\nPlugin version: **{version}** · Installed skills: **{len(skills)}** · Evaluation cases: **{len(cases)}** ({regulatory} regulatory + {targeted} targeted-entrypoint cases). Supported Python: **3.11, 3.12**. Acceptance status: consult matching revision-bound evidence; no pass is implied by metadata.\n{END}"

def sync(root=ROOT,write=False):
    block=metadata(root)
    for name in DOCS:
        path=root/name
        body=path.read_text(encoding="utf-8")
        if body.count(START)!=1 or body.count(END)!=1:
            raise ValueError("Missing or duplicate generated block: "+name)
        updated=re.sub(re.escape(START)+r".*?"+re.escape(END),lambda _:block,body,flags=re.S)
        if updated!=body:
            if not write:
                raise ValueError("Stale documentation: "+name)
            path.write_text(updated,encoding="utf-8")
        if re.search(r"all 43 skills|Policy rating, review evidence|scenarios, recommendation|unless publication is authorized",updated):
            raise ValueError("Obsolete acceptance contract: "+name)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    sync(write=parser.parse_args().write)
    print("Documentation metadata validated")
