"""Review checklist for legal and distribution channels; no legal conclusions."""
import argparse
from datetime import date
import json
from pathlib import Path
import re

REFERENCES={
 "singapore_financial_research":"https://sso.agc.gov.sg/Act/FAA2001?WholeDoc=1",
 "singapore_privacy":"https://sso.agc.gov.sg/Act/PDPA2012",
 "target_markets":"https://www.mas.gov.sg/",
 "openai_package":"https://developers.openai.com/plugins/build/plugins",
 "openai_submission":"https://developers.openai.com/plugins/deploy/submission",
 "copilot_marketplace":"https://docs.github.com/en/copilot/reference/plugin-and-marketplace-reference",
}
def template(revision,archive_sha256):
    if not isinstance(revision,str) or not re.fullmatch(r"[0-9a-f]{40}",revision) or not isinstance(archive_sha256,str) or not re.fullmatch(r"[0-9a-f]{64}",archive_sha256):
        raise ValueError("Exact revision and archive digest required")
    return {"version":1,"revision":revision,"archive_sha256":archive_sha256,"target_markets":[],
            "checks":{k:{"reference":v,"status":"unreviewed","reviewer":"","review_date":None,
                         "evidence_sha256":None,"scope":""} for k,v in REFERENCES.items()}}
def assess(record,revision,archive_sha256):
    expected=template(revision,archive_sha256)
    if set(record)!=set(expected) or any(record[k]!=expected[k] for k in ("version","revision","archive_sha256")):
        raise ValueError("Review binding mismatch")
    if set(record["checks"])!=set(REFERENCES):raise ValueError("Review checklist mismatch")
    markets=record["target_markets"]
    if not isinstance(markets,list) or any(not isinstance(x,str) or not x.strip() for x in markets):
        raise ValueError("Invalid target markets")
    blocked=[] if markets else ["target_markets"]
    for k,row in record["checks"].items():
        try:
            valid_date=date.fromisoformat(row["review_date"]).isoformat()==row["review_date"] and date.fromisoformat(row["review_date"])<=date.today()
        except (ValueError,TypeError,KeyError):valid_date=False
        if (row.get("reference")!=REFERENCES[k] or row.get("status")!="pass" or not valid_date
                or not all(isinstance(row.get(f),str) and row[f].strip() for f in ("reviewer","scope"))
                or not isinstance(row.get("evidence_sha256"),str) or not re.fullmatch(r"[0-9a-f]{64}",row["evidence_sha256"])):
            blocked.append(k)
    return {"version":1,"revision":revision,"archive_sha256":archive_sha256,
            "status":"blocked" if blocked else "recorded_review_complete","blocked":blocked,
            "scope":"Recorded reviewer statements only; no authentication, legal certification or platform approval."}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("revision","archive-sha256","out"):p.add_argument("--"+k,required=True)
    p.add_argument("--record")
    a=p.parse_args()
    try:
        result=assess(json.loads(Path(a.record).read_text()),a.revision,a.archive_sha256) if a.record else template(a.revision,a.archive_sha256)
        with Path(a.out).open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
        return 2 if result.get("status")=="blocked" else 0
    except (ValueError,KeyError,TypeError,AttributeError,OSError):return 2
if __name__=="__main__":raise SystemExit(main())
