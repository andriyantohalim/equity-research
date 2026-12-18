"""Prepare actual rendered PDF pages and a hash-bound human design checklist."""
import argparse
from pathlib import Path
from audit import sha_file
from research import read,write
from verify_reports import verify_directory

CRITERIA=("executive summary concise and executive-first",
          "company-specific narrative and no redundant missing-data filler",
          "legible charts, axes, units, date windows and source labels",
          "no clipping, collisions, unintended whitespace or blank pages",
          "tables, navigation, page breaks and references readable",
          "conditional estimates and evidence gaps clearly distinguished")

def prepare(directory,out):
    directory=Path(directory).resolve();out=Path(out).resolve()
    if out.exists() or out.is_relative_to(directory) or directory.is_relative_to(out):
        raise ValueError("Use a new disjoint review directory")
    verify_directory(directory,required={"pdf","html"})
    audit=read(directory/"research-audit.json")
    quality=read(directory/"report-quality.json")
    if quality["status"]!="structural_pass":
        raise ValueError("Report quality receipt is not passing")
    import pypdfium2 as pdfium
    out.mkdir(parents=True)
    doc=pdfium.PdfDocument(str(directory/"research.pdf"))
    pages=[]
    try:
        for i in range(len(doc)):
            page=doc[i]
            try:
                bitmap=page.render(scale=1.5)
                try:
                    im=bitmap.to_pil().convert("RGB")
                    if min(im.size)<200 or all(a==b for a,b in im.getextrema()):
                        raise ValueError("Blank or undersized rendered page")
                    target=out/f"page-{i+1:03d}.png"
                    im.save(target)
                    pages.append({"page":i+1,"file":target.name,"sha256":sha_file(target),
                                  "pixels":list(im.size)})
                finally:bitmap.close()
            finally:page.close()
    finally:doc.close()
    if not pages:
        raise ValueError("No rendered PDF pages")
    record={"version":1,"status":"independent_review_required",
            "snapshot_sha256":audit["snapshot_sha256"],
            "audit_sha256":sha_file(directory/"research-audit.json"),
            "pdf_sha256":sha_file(directory/"research.pdf"),
            "html_sha256":sha_file(directory/"research.html"),
            "synthetic":read(directory/"report-model.json")["synthetic"],
            "pages":pages,"reviewer":None,
            "checks":[{"criterion":k,"status":"unreviewed","evidence":""} for k in CRITERIA],
            "limitations":"Raster smoke checks only. Review every page and browser layout manually."}
    write(out/"design-review.json",record)
    return record

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory",required=True);p.add_argument("--out",required=True)
    a=p.parse_args()
    try:prepare(a.directory,a.out)
    except (ValueError,OSError,KeyError,TypeError,ImportError):
        return 2
    return 0

if __name__=="__main__":raise SystemExit(main())
