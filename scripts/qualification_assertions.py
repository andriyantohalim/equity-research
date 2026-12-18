"""Fail-closed assertions for recorded fictional outputs."""
import json
import sys
from pathlib import Path

def check(kind,data):
    if kind=="samples":
        return data["synthetic"] is True and data["status"]=="structural_pass" and len(data["samples"])==3 and all(x["rating"]=="NO_RATING" and len(x["formats"])==5 for x in data["samples"])
    if kind=="decision":return data["rating"]=="NO_RATING" and data["status"]=="blocked"
    if kind=="report":return data["rating"]=="NO_RATING" and bool(data["artifacts"])
    return False

if __name__=="__main__":
    try:ok=len(sys.argv)==3 and check(sys.argv[1],json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")))
    except (OSError,ValueError,KeyError,TypeError):ok=False
    raise SystemExit(0 if ok else 2)
