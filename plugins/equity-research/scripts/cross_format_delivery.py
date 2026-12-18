"""Compare independently reopened qualified artifacts against the same selected scope and snapshot."""
import argparse
import json
from pathlib import Path
from guardrail_engine import digest
from security_guard import read_json
from execution_receipt import sha
from qualified_report import verify_delivery
from runtime_profile import ROOT

FORMATS=("pdf","docx","xlsx","pptx","html")

def compare(source,entries,*,evidence=None,require_all=False,verify=verify_delivery):
    source=Path(source).resolve(strict=True)
    if not isinstance(entries,list) or not 2<=len(entries)<=len(FORMATS):raise ValueError("Two or more distinct artifact formats required")
    rows=[];seen=set();scope=None;semantic=None;exhibits=None;pixels=None
    input_hash=sha(source)
    for entry in entries:
        if not isinstance(entry,dict) or set(entry)!={"format","directory","request","pending","reply"}:raise ValueError("Exact artifact verification inputs required")
        fmt=entry["format"];request=entry["request"]
        if fmt not in FORMATS or fmt in seen:raise ValueError("Distinct supported formats required")
        seen.add(fmt)
        scope_value=digest({"profile":request["profile"],"features":sorted(request["features"]),"scope_prefix":request["scope"].rsplit(" | ",1)[0]})
        if scope is None:scope=scope_value
        if scope!=scope_value:raise ValueError("Selected report scopes differ")
        result=verify(source,entry["directory"],request,pending=entry["pending"],reply=entry["reply"],fmt=fmt,evidence=evidence)
        if result["status"]!="hashes_match" or result["delivery_state"]!="verified_engine_artifact" or result["execution_level"]!="engine_executed":raise ValueError("Qualified artifact verification required")
        if semantic is None:semantic=result["semantic_sha256"];exhibits=result["exhibits_sha256"];pixels=result["exhibit_pixels"]
        if (semantic,exhibits,pixels)!=(result["semantic_sha256"],result["exhibits_sha256"],result["exhibit_pixels"]):raise ValueError("Cross-format numerical, narrative or visual exhibit divergence")
        rows.append({"format":fmt,"artifact_sha256":result["artifact_sha256"],"receipt_sha256":result["receipt_sha256"]})
    if require_all and seen!=set(FORMATS):raise ValueError("All five requested formats required")
    if sha(source)!=input_hash:raise ValueError("Input changed during verification")
    return {"status":"verified_local_consistency","input_sha256":input_hash,"selected_scope_sha256":scope,
            "semantic_sha256":semantic,"exhibits_sha256":exhibits,"formats":sorted(seen),"artifacts":rows,
            "rating":"NO_RATING","independent_review":"not_established","host_acceptance":"not_established",
            "scope":"Reopened selected-scope artifacts, text and exhibit pixels agree in this environment; not independent source, layout or spreadsheet recalculation approval."}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",required=True);p.add_argument("--entries",required=True);p.add_argument("--evidence");p.add_argument("--require-all",action="store_true");p.add_argument("--out",required=True);a=p.parse_args(argv)
    try:
        result=compare(a.input,read_json(a.entries),evidence=read_json(a.evidence) if a.evidence else None,require_all=a.require_all)
        out=Path(a.out).resolve()
        if out==ROOT or ROOT in out.parents:raise ValueError("External output required")
        with out.open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
        print(json.dumps(result,indent=2));return 0
    except (ValueError,OSError,KeyError,TypeError,AttributeError,ImportError):
        print(json.dumps({"status":"blocked","rating":"NO_RATING"}));return 2
if __name__=="__main__":raise SystemExit(main())
