"""Reconcile an audited report directory with its exact canonical research snapshot."""
import argparse
import base64
import csv
import hashlib
from html.parser import HTMLParser
from pathlib import Path
from audit import sha_file
from chart_provenance import sources
from guardrail_engine import digest
from research import read,write,validate,valuation,METRICS
from verify_reports import verify_directory,FORMATS
from report_quality import exhibit_audit
from reader_layout import blocks

class EmbeddedImages(HTMLParser):
    def __init__(self):
        super().__init__();self.hashes=[]
    def handle_starttag(self,tag,attrs):
        if tag!="img":return
        src=dict(attrs).get("src","")
        prefix="data:image/png;base64,"
        if not src.startswith(prefix):
            raise ValueError("Unexpected external or unsupported HTML image")
        self.hashes.append(hashlib.sha256(base64.b64decode(src[len(prefix):],validate=True)).hexdigest())

def financial_csv(d,path):
    fields=["period_end","period_type","available_on","currency","source_id",*METRICS]
    def cell(v):
        if v is None:return ""
        if isinstance(v,str) and v.startswith(("=","+","-","@","\t","\r")):return "'"+v
        return str(v)
    with path.open(encoding="utf-8",newline="") as f:rows=list(csv.reader(f))
    if len(rows)<2 or rows[1]!=fields:
        raise ValueError("Financial export columns mismatch")
    expected=[[cell(row.get(k)) for k in fields] for row in d["financials"]]
    if rows[2:]!=expected:
        raise ValueError("Financial export differs from canonical snapshot")

def inspect(d,directory,required=FORMATS):
    directory=Path(directory).resolve()
    if validate(d)["errors"]:
        raise ValueError("Invalid research input")
    verified=verify_directory(directory,required=required)
    audit=read(directory/"research-audit.json")
    model=read(directory/"report-model.json")
    quality=read(directory/"report-quality.json")
    if audit["snapshot_sha256"]!=digest(d) or model["security"]!=d["security"] or model["as_of"]!=d["as_of"]:
        raise ValueError("Report snapshot binding mismatch")
    if model["synthetic"]!=d.get("synthetic",False) or verified["rating"]!="NO_RATING":
        raise ValueError("Report policy or fixture marker mismatch")
    if digest(model["valuation"])!=digest(valuation(d)):
        raise ValueError("Canonical valuation calculations mismatch")
    listed={r["path"] for r in audit["artifacts"]}
    if not {"report-quality.json","charts/chart-manifest.json","charts/financials.csv"}<=listed:
        raise ValueError("Missing audited qualification inputs")
    chart_dir=directory/"charts"
    manifest=read(chart_dir/"chart-manifest.json")
    if manifest["snapshot_sha256"]!=digest(d):
        raise ValueError("Chart snapshot mismatch")
    names=[r["file"] for r in manifest["charts"]]
    if len(names)!=len(set(names)) or {"charts/"+n for n in names}!={n for n in listed if n.startswith("charts/") and n.endswith(".png")}:
        raise ValueError("Chart manifest and audit inventory mismatch")
    images=[]
    for name in names:
        if Path(name).name!=name:
            raise ValueError("Unsafe chart name")
        path=chart_dir/name
        sources(path,d)
        images.append(path)
    financial_csv(d,chart_dir/"financials.csv")
    if quality["status"]!="structural_pass" or quality["error_count"]!=0:
        raise ValueError("Report quality checks did not pass")
    exports={row["format"]:row for row in quality["exports"]}
    if len(exports)!=len(quality["exports"]) or set(exports)!=set(verified["formats"]):
        raise ValueError("Quality receipt format mismatch")
    expected=exhibit_audit(images,blocks(d,model,images))
    for fmt in ("pdf","html"):
        if fmt not in exports:continue
        if exports[fmt]["exhibits"]!=expected:
            raise ValueError("Reader exhibit selection mismatch")
        from report_quality import inspect_artifact
        if inspect_artifact(directory/("research."+fmt),fmt)["embedded_images"]!=len(expected["selected"]):
            raise ValueError("Reader image count mismatch")
    if "html" in exports:
        parser=EmbeddedImages()
        parser.feed((directory/"research.html").read_text(encoding="utf-8"))
        if parser.hashes!=[sha_file(chart_dir/n) for n in expected["selected"]]:
            raise ValueError("Embedded HTML chart bytes differ from selected exhibits")
    if quality["usefulness"]["status"]=="blocked":
        raise ValueError("Automated usefulness checks blocked")
    return {"version":1,"status":"structural_pass","snapshot_sha256":digest(d),
            "audit_sha256":sha_file(directory/"research-audit.json"),"synthetic":d.get("synthetic",False),
            "formats":verified["formats"],"chart_count":len(images),
            "checks":["audit and artifact hashes","canonical valuation recomputation",
                      "canonical financial CSV values","chart provenance inventory",
                      "reader exhibit selections","HTML image byte identity where present"],
            "independent_review":"not_performed",
            "limitations":"No external source truth, chart pixel-to-value inference, PDF visual accuracy, editorial or spreadsheet recalculation certification."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("input","directory","out"):p.add_argument("--"+k,required=True)
    a=p.parse_args()
    try:
        target=Path(a.out).resolve()
        if target.exists() or target.is_relative_to(Path(a.directory).resolve()):
            raise ValueError("Use a new external receipt path")
        write(target,inspect(read(a.input),a.directory))
    except (ValueError,KeyError,TypeError,OSError,ImportError,AttributeError):return 2
    return 0

if __name__=="__main__":raise SystemExit(main())
