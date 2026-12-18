"""Import a detached signature from a separately controlled reviewer; never sign."""
import argparse
import base64
import json
from pathlib import Path
from research import read
from review_guard import review_guard, FIELDS
from guardrail_engine import canonical, load_policy
from audit import reject_overwrite

def attach(d,ledger,proposal_bytes,signature):
    if not isinstance(ledger,dict) or "review_attestation" in ledger:
        raise ValueError("Expected an unsigned ledger")
    if len(proposal_bytes)>2000000 or len(signature)!=64:
        raise ValueError("Invalid proposal or detached signature size")
    proposal=json.loads(proposal_bytes)
    if not isinstance(proposal,dict) or set(proposal)!=FIELDS-{"signature"} or canonical(proposal)!=proposal_bytes:
        raise ValueError("Invalid canonical unsigned proposal")
    signed={**ledger,"review_attestation":{**proposal,"signature":base64.b64encode(signature).decode("ascii")}}
    issues=review_guard(d,signed,load_policy())
    if issues:
        raise ValueError("Independent review verification failed")
    return signed

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("snapshot","ledger","proposal","signature","out"):
        p.add_argument("--"+k,required=True)
    a=p.parse_args()
    try:
        reject_overwrite(a.out,a.snapshot,a.ledger,a.proposal,a.signature)
        with open(a.proposal,"rb") as f: proposal=f.read(2000001)
        with open(a.signature,"rb") as f: signature=f.read(65)
        signed=attach(read(a.snapshot),read(a.ledger),proposal,signature)
        target=Path(a.out)
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as f: f.write(canonical(signed))
        print("Signature verified; run workflow.py check for the full publication decision.")
        return 0
    except (ValueError,TypeError,KeyError,AttributeError,OSError,OverflowError):
        print("Review import blocked; no approval issued.")
        return 2

if __name__=="__main__":
    raise SystemExit(main())
