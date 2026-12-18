"""Verify actual report rating/disclaimer before exposing generated files."""
import math
import re
from html.parser import HTMLParser
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from urllib.parse import parse_qsl,urlsplit
from security_guard import scan

HEADING="Research Conclusion"
def ensure_safe_output(d,ledger):
    from regulatory_guard import check_snapshot
    check_snapshot(d)
    if scan(d) or scan(ledger):
        raise ValueError("Suspected embedded instruction or secret; report output quarantined")
    for s in d.get("sources",[]):
        u=urlsplit(s["url"])
        if u.username or u.password or any(re.search(r"(?:token|secret|key|password|signature|auth|credential)",k,re.I) for k,_ in parse_qsl(u.query,keep_blank_values=True)):
            raise ValueError("Sensitive source URL; report output quarantined")

def norm(x):
    return " ".join(x.split())

def assert_text(text,model,reader=False):
    from regulatory_guard import check_text
    check_text(text)
    normalized=norm(text)
    if normalized.count(norm(model["disclaimer"]))!=1:
        raise ValueError("Generated artifact disclaimer missing or inconsistent")
    from report_model import RESEARCH_NOTICE
    if model["rating"]!="NO_RATING":
        raise ValueError("Model must retain research-only policy")
    notice=norm(RESEARCH_NOTICE)
    if normalized.count(notice)!=1 or HEADING+" "+notice not in normalized or "NO_RATING" in normalized:
        raise ValueError("Generated research-only notice missing or inconsistent")

class ReportHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts=[]
    def handle_data(self,data):
        self.parts.append(data)

def xlsx_text(path):
    with ZipFile(path) as z:
        strings=ET.fromstring(z.read("xl/sharedStrings.xml"))
        values=["".join(x.itertext()) for x in strings.findall("{*}si")]
        sheet=ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        pairs=[]
        for row in sheet.findall(".//{*}row"):
            cells=[]
            for c in row.findall("{*}c"):
                v=c.find("{*}v")
                if c.attrib.get("t")=="s" and v is not None:
                    cells.append(values[int(v.text)])
            if len(cells)>=2:
                pairs.append(cells)
        # Match section and rating in the same row, not a stray occurrence.
        names=ET.fromstring(z.read("xl/workbook.xml")).findall(".//{*}sheet")
        last=ET.fromstring(z.read("xl/worksheets/sheet"+str(len(names))+".xml"))
        disclosure=[values[int(v.text)] for c in last.findall(".//{*}c") for v in c.findall("{*}v") if c.attrib.get("t")=="s"]
        return "\n".join([" ".join(x) for x in pairs]+disclosure)

def verify_xlsx_valuation(path,model):
    with ZipFile(path) as z:
        sheets=ET.fromstring(z.read("xl/workbook.xml")).findall(".//{*}sheet")
        indices={s.attrib["name"]:i+1 for i,s in enumerate(sheets)}
        for sheet,columns in (("Valuation",("B","C","D")),("DCF model",("J","K","L"))):
            root=ET.fromstring(z.read("xl/worksheets/sheet"+str(indices[sheet])+".xml"))
            cells={c.attrib["r"]:c for c in root.findall(".//{*}c")}
            for i,row in enumerate(model.get("valuation",[]),2):
                for col,key in zip(columns,("enterprise_value","equity_value","per_share")):
                    cell=cells.get(col+str(i))
                    v=cell.find("{*}v") if cell is not None else None
                    if v is None or not math.isclose(float(v.text),row[key],rel_tol=1e-10,abs_tol=1e-10):
                        raise ValueError("Generated workbook valuation differs from canonical model")
                    if sheet=="DCF model" and cell.find("{*}f") is None:
                        raise ValueError("Generated workbook DCF formula missing")

def assert_order(text,model,front_only=False,reader=False):
    # Minimal diagnostic models have no section contract. Full exports always do.
    if "sections" not in model:
        return
    headings=["Executive Summary","Research Thesis","Bullish and Bearish Considerations",
              "Bull, Base and Bear Scenarios","Research Conclusion"]
    normalized=norm(text)
    end=0
    for heading in headings if front_only else []:
        index=normalized.find(heading,end)
        if index<0:
            raise ValueError("Generated artifact front section missing or out of order: "+heading)
        end=index+len(heading)
    immediate=normalized.find(norm(model["disclaimer"]),end)
    if front_only and immediate<0:
        raise ValueError("Generated artifact recommendation disclaimer missing")
    if not front_only:
        # Renderers emit standalone headings; prose may mention their names
        # (e.g. "Missing detailed Company Overview"). Never treat such
        # references as section boundaries.
        brief=reader and model.get('reader_profile')=='brief'
        required = ["Executive Summary","Company Overview","Research Conclusion","Sources","Disclaimer"] if brief else headings + ["Company Overview", "Sources", "Disclaimer"]
        lines = [norm(line) for line in text.splitlines() if norm(line)]
        positions = []
        for heading in required:
            matches = [i for i, line in enumerate(lines) if line == heading]
            if len(matches) != 1:
                raise ValueError("Generated artifact section missing or ambiguous: " + heading)
            positions.append(matches[0])
        if positions != sorted(positions):
            raise ValueError("Generated artifact detailed research or final disclaimer out of order")
        if brief:
            if any(line in headings[1:4] for line in lines):
                raise ValueError('Generated brief contains unsupported thesis or scenarios')
            conclusion,sources,final_heading=positions[-3:]
            detail=sources
        else:
            conclusion, detail, sources, final_heading = positions[-4:]
        disclaimer = norm(model["disclaimer"])
        if (norm(text).count(disclaimer)!=1 or disclaimer not in norm(" ".join(lines[final_heading + 1:]))):
            raise ValueError("Generated artifact detailed research or final disclaimer out of order")

def verify_xlsx_structure(path,model):
    if "sections" not in model:
        return
    with ZipFile(path) as z:
        sheets=ET.fromstring(z.read("xl/workbook.xml")).findall(".//{*}sheet")
        names=[s.attrib["name"] for s in sheets]
        if names[:2]!=["Investment Summary","Detailed Research"] or names[-1]!="Disclaimer":
            raise ValueError("Generated workbook sheet ordering differs from report contract")
        if "DCF What-if" not in names:
            raise ValueError("Exploratory DCF sheet missing")
        strings=ET.fromstring(z.read("xl/sharedStrings.xml"))
        values=["".join(x.itertext()) for x in strings.findall("{*}si")]
        last=ET.fromstring(z.read("xl/worksheets/sheet"+str(len(names))+".xml"))
        texts=[values[int(v.text)] for c in last.findall(".//{*}c") for v in c.findall("{*}v") if c.attrib.get("t")=="s"]
        if norm(model["disclaimer"]) not in [norm(t) for t in texts]:
            raise ValueError("Generated workbook final disclaimer missing")

def verify_export(path,fmt,model):
    if fmt=="docx":
        from docx import Document
        doc=Document(path)
        text="\n".join(p.text for p in doc.paragraphs)
        from regulatory_guard import check_tree
        check_tree([cell.text for table in doc.tables for row in table.rows for cell in row.cells])
    elif fmt=="pptx":
        from pptx import Presentation
        prs=Presentation(path)
        # Footer is separate; keep title followed by actual content.
        lines=[]
        for s in prs.slides:
            title=s.shapes.title
            if title is not None:
                lines.append(title.text)
            for shape in s.shapes:
                if shape==title or not shape.has_text_frame:
                    continue
                if shape.top>prs.slide_height*.9:
                    continue
                if title is not None and shape.shape_id==title.shape_id:
                    continue
                lines.append(shape.text)
        text="\n".join(lines)
        from regulatory_guard import check_tree
        check_tree([shape.text for slide in prs.slides for shape in slide.shapes if shape.has_text_frame])
    elif fmt=="pdf":
        from pypdf import PdfReader
        text="\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
    elif fmt=="html":
        parser=ReportHTML()
        parser.feed(path.read_text(encoding="utf-8"))
        text="\n".join(parser.parts)
    elif fmt=="xlsx":
        text=xlsx_text(path)
        from regulatory_guard import check_tree
        with ZipFile(path) as z:
            strings=ET.fromstring(z.read("xl/sharedStrings.xml"))
            check_tree(["".join(x.itertext()) for x in strings.findall("{*}si")])
        verify_xlsx_valuation(path,model)
        verify_xlsx_structure(path,model)
    else:
        raise ValueError("Unknown export type")
    reader=fmt in ('pdf','html','docx','pptx') and model.get('reader_profile') in ('brief','standard')
    assert_text(text,model,reader=reader)
    assert_order(text,model,front_only=fmt=="xlsx",reader=reader)
