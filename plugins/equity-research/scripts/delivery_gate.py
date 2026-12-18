"""Host-facing final local verification; never certify an arbitrary substitute artifact."""
import argparse,json
from pathlib import Path
from security_guard import read_json
from execution_receipt import sha
from factual_fallback import brief
from artifact_scope_guard import assess

def blocked():
    return {"status":"blocked","delivery_state":"withheld","rating":"NO_RATING","host_acceptance":"not_established"}

def report(source,directory,request,*,fmt="pdf",pending=None,reply=None,evidence=None):
    try:
        from qualified_report import verify_delivery
        result=verify_delivery(source,directory,request,fmt=fmt,pending=pending,reply=reply,evidence=evidence)
        if result.get("status")!="hashes_match" or result.get("delivery_state")!="verified_engine_artifact":
            return blocked()
        return result
    except (OSError,ValueError,KeyError,TypeError,AttributeError,ImportError,OverflowError):
        return blocked()

def factual(facts,bootstrap,artifact):
    try:
        path=Path(artifact)
        if path.is_symlink() or path.suffix!=".md" or not path.is_file() or path.stat().st_size>20_000_000:
            return blocked()
        if path.read_bytes()!=brief(facts,bootstrap).encode("utf-8") or assess(path)["status"]!="screened_candidate":
            return blocked()
        return {"status":"hashes_match","delivery_state":"verified_factual_brief","execution_level":"skills_guided_only",
                "artifact_sha256":sha(path),"rating":"NO_RATING","host_acceptance":"not_established"}
    except (OSError,ValueError,KeyError,TypeError,AttributeError,ImportError,OverflowError):
        return blocked()

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="kind",required=True)
    a=sub.add_parser("report")
    for key in ("input","directory","configuration"):a.add_argument("--"+key,required=True)
    a.add_argument("--format",default="pdf");a.add_argument("--pending");a.add_argument("--reply");a.add_argument("--evidence")
    b=sub.add_parser("factual")
    for key in ("facts","bootstrap","artifact"):b.add_argument("--"+key,required=True)
    args=p.parse_args()
    try:
        if args.kind=="report":
            result=report(args.input,args.directory,read_json(args.configuration),fmt=args.format,
                          pending=read_json(args.pending) if args.pending else None,reply=read_json(args.reply) if args.reply else None,
                          evidence=read_json(args.evidence) if args.evidence else None)
        else:result=factual(read_json(args.facts),read_json(args.bootstrap),args.artifact)
    except (OSError,ValueError,KeyError,TypeError,AttributeError,ImportError):result=blocked()
    print(json.dumps(result));return 0 if result["status"]=="hashes_match" else 2
if __name__=="__main__":raise SystemExit(main())
