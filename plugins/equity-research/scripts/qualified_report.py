"""Unified host-facing scoped report generation with actual execution evidence.

Existing diagnostic renderers are not substitutes for this scoped delivery path.
"""
import argparse
import json
from pathlib import Path
from research import read,validate
from security_guard import scan
from acknowledgement_flow import gate
from scoped_report import build_scoped_report,scope_for
from scoped_export import export,verify,SUFFIX,compact,plain
from research_session import execute,verify_session
from execution_receipt import sha,engine_digest,execution_identity
from execution_state import advance,require_complete,REPORT
from guardrail_engine import digest
from runtime_profile import ROOT
from research_quality_gate import quality
from qualified_exhibits import model as exhibit_model,render as render_exhibits,text_with_exhibits,expected_images

FEATURE_COMMANDS={"fundamentals":("fundamentals",),"technical":("technical",),
                  "competitive":("competitive",),"financial_health":("financial-health",),
                  "conditional_valuation":("valuation","valuation-metrics"),
                  "balanced_thesis":("fundamentals",),"scenarios":("fundamentals","valuation"),
                  "monte_carlo":("valuation","advanced-analysis")}

def required_commands(request):
    # Even narrative-only scoped engine reports require actual baseline calculations.
    return sorted({"fundamentals",*(c for f in request["features"] for c in FEATURE_COMMANDS.get(f,()))})

def report_text(snapshot,request,acknowledgement,fmt,quality_result):
    text=build_scoped_report(snapshot,request,acknowledgement,output=fmt)
    lines=text.splitlines()
    lines.insert(2,"Execution level: Engine-executed research; local evidence only, not independently verified.")
    lines.insert(3,"Equity Research package: "+execution_identity()["plugin_version"]+"; verify the accompanying local execution receipt.")
    lines.insert(4,"Research coverage: "+quality_result["status"].replace("_"," ")+".")
    for gap in reversed(quality_result["gaps"]):lines.insert(5,"Limitation: "+gap+".")
    return "\n".join(lines)+"\n"

def produce(source,destination,request,*,pending=None,reply=None,fmt="pdf",evidence=None):
    source=Path(source).resolve(strict=True);out=Path(destination).resolve()
    snapshot=read(source)
    if validate(snapshot)["errors"] or scan(snapshot):raise ValueError("Invalid or unsafe snapshot")
    if fmt not in SUFFIX or request["scope"]!=scope_for(snapshot,fmt):
        raise ValueError("Report scope mismatch")
    acknowledgement,consent=gate(request,pending,reply)
    if consent["status"]!="permitted":raise ValueError("Research scope not permitted")
    # Validate feature dependencies before any execution or export.
    features=set(request["features"])
    if ("competitive" in features)!=("objective_peer_rankings" in features) or ("monte_carlo" in features and not {"scenarios","conditional_valuation"}<=features):
        raise ValueError("Inconsistent selected capabilities")
    if out==ROOT or ROOT in out.parents:raise ValueError("External output directory required")
    commands=required_commands(request)
    quality_result=quality(snapshot,request,evidence)
    out.mkdir(parents=True,exist_ok=False)
    identity=execution_identity()
    result={"version":2,**identity,"execution_states":["requested","scope_permitted","quality_checked"],"status":"blocked","execution_level":"skills_guided_only","delivery_state":"withheld","rating":"NO_RATING",
            "snapshot_sha256":digest(snapshot),"input_sha256":sha(source),"engine_sha256":engine_digest(),"format":fmt,
            "configuration_sha256":digest(request),"consent":consent,"quality":quality_result}
    try:
        if quality_result["status"]=="blocked":return result
        session=execute(source,out/"session",commands,exports=True)
        if session["status"]!="completed":return result
        observed=verify_session(source,out/"session",commands,exports=True)
        advance(result["execution_states"],"engines_verified",REPORT)
        exhibits=exhibit_model(snapshot,request,source,out/"session",commands)
        images=render_exhibits(exhibits) if fmt!="markdown" else []
        text=text_with_exhibits(report_text(snapshot,request,acknowledgement,fmt,quality_result),exhibits)
        target=out/("research"+SUFFIX[fmt])
        export(text,target,fmt,images)
        advance(result["execution_states"],"artifact_created",REPORT)
        verify(text,target,fmt,images)
        advance(result["execution_states"],"artifact_reopened",REPORT)
        if sha(source)!=result["input_sha256"] or execution_identity()!=identity:
            target.unlink()
            return result
        result.update(status="completed",execution_level="engine_executed",delivery_state="engine_artifact_created",session_sha256=observed["session_sha256"],
                      exhibits_sha256=digest(exhibits),exhibit_pixels=expected_images(images),semantic_sha256=digest(compact(plain(text))),
                      artifact={"name":target.name,"sha256":sha(target),"bytes":target.stat().st_size},
                      independent_review="not_established")
    finally:
        if result["status"]!="completed":advance(result["execution_states"],"blocked",REPORT)
        with (out/"report-receipt.json").open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
    return result

def verify_delivery(source,destination,request,*,pending=None,reply=None,fmt="pdf",evidence=None):
    source=Path(source).resolve(strict=True);out=Path(destination).resolve(strict=True)
    snapshot=read(source)
    if fmt not in SUFFIX or request["scope"]!=scope_for(snapshot,fmt):raise ValueError("Report scope mismatch")
    acknowledgement,consent=gate(request,pending,reply)
    quality_result=quality(snapshot,request,evidence)
    record=read(out/"report-receipt.json")
    expected={"version":2,**execution_identity(),"status":"completed","execution_level":"engine_executed","delivery_state":"engine_artifact_created","rating":"NO_RATING",
              "snapshot_sha256":digest(snapshot),"input_sha256":sha(source),"engine_sha256":engine_digest(),
              "format":fmt,"configuration_sha256":digest(request),"consent":consent,"quality":quality_result,
              "independent_review":"not_established"}
    if consent["status"]!="permitted" or quality_result["status"]=="blocked" or any(record.get(k)!=v for k,v in expected.items()):
        raise ValueError("Report receipt mismatch")
    require_complete(record.get("execution_states"),REPORT)
    session=verify_session(source,out/"session",required_commands(request),exports=True)
    if record.get("session_sha256")!=session["session_sha256"]:raise ValueError("Session binding mismatch")
    target=out/("research"+SUFFIX[fmt])
    if target.is_symlink() or not target.is_file() or record.get("artifact")!={"name":target.name,"sha256":sha(target),"bytes":target.stat().st_size}:
        raise ValueError("Report artifact mismatch")
    exhibits=exhibit_model(snapshot,request,source,out/"session",required_commands(request))
    images=render_exhibits(exhibits) if fmt!="markdown" else []
    if record.get("exhibits_sha256")!=digest(exhibits) or record.get("exhibit_pixels")!=expected_images(images):raise ValueError("Exhibit receipt mismatch")
    text=text_with_exhibits(report_text(snapshot,request,acknowledgement,fmt,quality_result),exhibits)
    semantic=digest(compact(plain(text)))
    if record.get("semantic_sha256")!=semantic:raise ValueError("Semantic receipt mismatch")
    verify(text,target,fmt,images)
    return {"status":"hashes_match",**execution_identity(),"execution_level":"engine_executed","delivery_state":"verified_engine_artifact","rating":"NO_RATING",
            "receipt_sha256":sha(out/"report-receipt.json"),"artifact_sha256":sha(target),
            "semantic_sha256":semantic,"exhibits_sha256":digest(exhibits),"exhibit_pixels":expected_images(images),
            "independent_review":"not_established","host_acceptance":"not_established"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("input","configuration","out"):p.add_argument("--"+k,required=True)
    p.add_argument("--verify",action="store_true");p.add_argument("--pending");p.add_argument("--reply");p.add_argument("--evidence");p.add_argument("--format",choices=tuple(SUFFIX),default="pdf");a=p.parse_args()
    try:
        operation=verify_delivery if a.verify else produce
        result=operation(a.input,a.out,read(a.configuration),pending=read(a.pending) if a.pending else None,reply=read(a.reply) if a.reply else None,fmt=a.format,evidence=read(a.evidence) if a.evidence else None)
        print(json.dumps(result,indent=2))
        return 0 if result["status"] in ("completed","hashes_match") else 2
    except (OSError,ValueError,KeyError,TypeError,AttributeError,ImportError):
        print(json.dumps({"status":"blocked","delivery_state":"withheld","rating":"NO_RATING"}));return 2
if __name__=="__main__":raise SystemExit(main())
