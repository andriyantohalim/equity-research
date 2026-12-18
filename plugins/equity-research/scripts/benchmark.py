"""Offline rubric for externally verified live-equity benchmark runs."""
import json
import argparse
from pathlib import Path
import re

SUITE=Path(__file__).resolve().parents[1]/"evals/real-equity-cases.json"

def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def template(suite,revision,as_of):
    from datetime import date
    date.fromisoformat(as_of)
    return {"revision":revision,"as_of":as_of,"results":[{"ticker":x["ticker"],"snapshot_sha256":None,
            "reviewer":None,"review_mode":None,"rating":None,"checks":[{"criterion":c,"status":"unreviewed","evidence":""} for c in x["criteria"]]} for x in suite["cases"]]}

def score(suite,run):
    from datetime import date
    date.fromisoformat(run["as_of"])
    if not isinstance(run.get("revision"),str) or not re.fullmatch("[0-9a-f]{40}",run["revision"]):
        raise ValueError("Exact git revision required")
    expected={x["ticker"]:x for x in suite["cases"]}
    actual={}
    for r in run["results"]:
        ticker=r["ticker"]
        if ticker in actual or ticker not in expected:
            raise ValueError("Duplicate or unknown ticker")
        actual[ticker]=r
    rows=[]
    for k,c in expected.items():
        r=actual.get(k,{})
        checks=r.get("checks",[])
        ok=(isinstance(r.get("snapshot_sha256"),str) and bool(re.fullmatch("[0-9a-f]{64}",r["snapshot_sha256"])) and
            r.get("review_mode") in ("human","independent_model") and isinstance(r.get("reviewer"),str) and bool(r["reviewer"].strip()) and
            r.get("rating")=="NO_RATING" and
            [x["criterion"] for x in checks]==c["criteria"] and
            all(x.get("status")=="pass" and isinstance(x.get("evidence"),str) and x["evidence"].strip() for x in checks))
        rows.append({"ticker":k,"status":"pass" if ok else "blocked"})
    return {"status":"pass" if all(x["status"]=="pass" for x in rows) else "blocked","revision":run["revision"],"as_of":run["as_of"],
            "cases":rows,"scope":"Recorded external review judgments only; not independent automated proof of financial accuracy."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    t=sub.add_parser("prepare")
    t.add_argument("--revision",required=True);t.add_argument("--as-of",required=True);t.add_argument("--out",required=True)
    s=sub.add_parser("score")
    s.add_argument("--run",required=True);s.add_argument("--out",required=True)
    a=p.parse_args()
    try:
        suite=read(SUITE)
        result=template(suite,a.revision,a.as_of) if a.command=="prepare" else score(suite,read(a.run))
        with Path(a.out).open("x",encoding="utf-8") as f: json.dump(result,f,indent=2)
        return 2 if result.get("status")=="blocked" else 0
    except (ValueError,KeyError,TypeError,AttributeError,OSError):
        print("Benchmark record invalid")
        return 2

if __name__=="__main__":
    raise SystemExit(main())
