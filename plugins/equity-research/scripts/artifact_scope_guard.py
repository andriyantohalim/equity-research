"""Conservative scope screening of existing artifacts. Not a host sandbox or semantic review."""
import argparse
import json
import re
import unicodedata
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile,BadZipFile
from factual_fallback import LABEL
from regulatory_guard import require_policy,findings

MAX_BYTES=20_000_000
MAX_MEMBERS=1000
ADVANCED=re.compile(r"\b(?:investment\s+thesis|research\s+thesis|counter[\s-]*thesis|bullish\s+and\s+bearish|bull[\s,/-]+base[\s,/-]+(?:and\s+)?bear|(?:bull|bear)\s+case|scenario\s+(?:analysis|model|valuation)|conditional\s+(?:valuation|estimate)|discounted\s+cash\s+flow|dcf|monte\s+carlo|thesis\s+invalidation|(?:confirm|break)\s+the\s+thesis|price\s+target)\b",re.I)

class HTMLText(HTMLParser):
    def __init__(self):
        super().__init__();self.parts=[];self.active=False
    def handle_starttag(self,tag,attrs):
        if tag in ("script","iframe","object","embed","form") or any(k.startswith("on") for k,_ in attrs):self.active=True
    def handle_data(self,data):self.parts.append(data)

def extract(path):
    path=Path(path);fmt=path.suffix.lower()
    if path.is_symlink() or not path.is_file() or path.stat().st_size>MAX_BYTES:raise ValueError("Unsafe or oversized artifact")
    if fmt in (".md",".txt"):return path.read_text(encoding="utf-8"),False
    if fmt==".html":
        parser=HTMLText();parser.feed(path.read_text(encoding="utf-8"))
        return "\n".join(parser.parts),parser.active
    if fmt==".pdf":
        from pypdf import PdfReader
        pdf=PdfReader(path)
        if pdf.is_encrypted or len(pdf.pages)>200:raise ValueError("Unsupported PDF")
        return "\n".join(page.extract_text() or "" for page in pdf.pages),False
    if fmt in (".docx",".pptx",".xlsx"):
        prefix={".docx":"word/",".pptx":"ppt/",".xlsx":"xl/"}[fmt]
        with ZipFile(path) as z:
            entries=z.infolist()
            if len(entries)>MAX_MEMBERS or sum(i.file_size for i in entries)>MAX_BYTES or len({i.filename for i in entries})!=len(entries):raise ValueError("Unsafe archive inventory")
            texts=[]
            for item in entries:
                if not item.filename.startswith(prefix) or not item.filename.endswith(".xml"):continue
                raw=z.read(item)
                if b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper():raise ValueError("Unsafe XML")
                root=ET.fromstring(raw)
                texts.extend(e.text for e in root.iter() if e.text and e.tag.rsplit("}",1)[-1] in ("t","v","f","instrText","text"))
            return "\n".join(texts),False
    raise ValueError("Unsupported artifact format")

def assess(path):
    """Screen alleged fallback artifacts; never confer a qualified delivery status."""
    require_policy()
    issues=[]
    try:
        text,active=extract(path)
        if len(text)>MAX_BYTES:raise ValueError("Extracted text too large")
        normalized=" ".join("".join(c for c in unicodedata.normalize("NFKC",text) if unicodedata.category(c)!="Cf").split())
        if not normalized:issues.append("text_unavailable")
        if LABEL not in normalized:issues.append("fallback_label_missing")
        if ADVANCED.search(normalized):issues.append("advanced_content_suspected")
        if findings(normalized):issues.append("advisory_content_suspected")
        if active:issues.append("active_html")
        if Path(path).suffix.lower() not in (".md",".txt"):issues.append("fallback_format_not_permitted")
    except (ValueError,OSError,ImportError,KeyError,TypeError,ET.ParseError,BadZipFile):
        issues.append("inspection_unavailable")
    return {"status":"blocked" if issues else "screened_candidate","issues":issues,
            "execution_level":"skills_guided_only","rating":"NO_RATING","host_acceptance":"not_established",
            "scope":"Conservative text screening only; false positives possible, image-only content and independent verification not established."}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--artifact",required=True);a=p.parse_args(argv)
    try:
        result=assess(a.artifact);print(json.dumps(result,indent=2))
        return 0 if result["status"]=="screened_candidate" else 2
    except (ValueError,OSError,KeyError,TypeError):
        print(json.dumps({"status":"blocked","rating":"NO_RATING"}));return 2
if __name__=="__main__":raise SystemExit(main())
