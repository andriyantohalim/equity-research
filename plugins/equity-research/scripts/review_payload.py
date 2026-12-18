"""Create canonical unsigned proposal bytes; no private key or approval."""
import argparse
from pathlib import Path
from research import read
from guardrail_engine import canonical,load_policy
from review_guard import payload
from audit import reject_overwrite

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("snapshot","ledger","reviewer","review-run-id","reviewed-at","out"):
        p.add_argument("--"+name,required=True)
    a=p.parse_args()
    try:
        reject_overwrite(a.out,a.snapshot,a.ledger)
        d,l=read(a.snapshot),read(a.ledger)
        review=(d.get("investment_thesis") or {}).get("review",{})
        if review.get("mode")!="independent" or review.get("status")!="PASS":
            raise ValueError("Independent review record required")
        proposal=payload(d,l,load_policy(),a.reviewer,a.review_run_id,a.reviewed_at)
        target=Path(a.out)
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as f:
            f.write(canonical(proposal))
        print("Unsigned proposal only; external independent reviewer must verify and sign.")
        return 0
    except (OSError,ValueError,TypeError,KeyError,AttributeError):
        print("Unable to create unsigned review proposal")
        return 2

if __name__=="__main__":
    raise SystemExit(main())
