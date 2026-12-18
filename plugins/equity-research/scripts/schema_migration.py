"""Explicit copy-only legacy-to-v2 migration; never reuse the previous approval."""
import argparse
import copy
from research import read,write,validate
from audit import reject_overwrite

def migrate(snapshot):
    if not isinstance(snapshot,dict) or snapshot.get("schema_version",1)!=1:
        raise ValueError("Only legacy v1 snapshots may be migrated")
    result=copy.deepcopy(snapshot)
    result["schema_version"]=2
    thesis=result.get("investment_thesis")
    if isinstance(thesis,dict):
        thesis.pop("review",None)
    gate=validate(result)
    if gate["errors"]:
        raise ValueError("Migration blocked: "+"; ".join(gate["errors"]))
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",required=True)
    p.add_argument("--out",required=True)
    a=p.parse_args()
    try:
        reject_overwrite(a.out,a.input)
        write(a.out,migrate(read(a.input)))
    except (ValueError,OSError,TypeError,KeyError) as exc:
        print("Migration blocked:",exc)
        return 2
    print("New v2 snapshot; prior review/ledger must not be reused")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
