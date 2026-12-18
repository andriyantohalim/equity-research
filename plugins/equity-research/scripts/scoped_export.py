"""Render selected research as text-first artifacts and verify extracted content.

No hidden calculation workbooks, unselected charts, or raw research sidecars.
The full diagnostic exporter remains separate.
"""
import html
from render_determinism import office_properties,workbook_properties,normalize_ooxml
import base64
import io
import os
import re
import tempfile
import textwrap
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from regulatory_guard import check_text
from report_model import RESEARCH_NOTICE
from thesis import DISCLAIMER

FORMATS=("markdown","chat","html","pdf","docx","xlsx","pptx")
SUFFIX={"markdown":".md","html":".html","pdf":".pdf","docx":".docx","xlsx":".xlsx","pptx":".pptx"}

def rows(text):
    for line in text.splitlines():
        if not line.strip():
            continue
        if line.startswith("# "):
            yield 1,line[2:]
        elif line.startswith("## "):
            yield 2,line[3:]
        else:
            yield 0,line

def plain(text):
    return "\n".join(value for _,value in rows(text))

def render(text,target,fmt,images=()):
    data=list(rows(text))
    if fmt=="markdown":
        target.write_text(text,encoding="utf-8")
    elif fmt=="html":
        body="\n".join("<"+("h"+str(level) if level else "p")+">"+html.escape(value)+"</"+("h"+str(level) if level else "p")+">" for level,value in data)
        if images:
            gallery=''.join('<img alt="Selected financial exhibit" style="max-width:100%;height:auto" src="data:image/png;base64,'+base64.b64encode(img).decode('ascii')+'">' for img in images)
            body=body.replace('<h2>Selected financial exhibits</h2>','<h2>Selected financial exhibits</h2>'+gallery,1)
        target.write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Equity research</title><style>body{font:16px/1.55 system-ui,sans-serif;color:#182c40;max-width:850px;margin:48px auto;padding:0 24px}h1{font-size:30px}h2{font-size:20px;border-bottom:1px solid #b7c2ca;padding-bottom:6px;margin-top:30px}p{overflow-wrap:anywhere}</style></head><body>'+body+'</body></html>',encoding="utf-8")
    elif fmt=="docx":
        from docx import Document
        from docx.shared import Pt, RGBColor, Inches
        doc=Document()
        office_properties(doc)
        doc.styles["Normal"].font.size=Pt(10)
        doc.styles["Normal"].font.color.rgb=RGBColor.from_string("182C40")
        for level,value in data:
            if level==2 and value=="Disclaimer":doc.add_page_break()
            if level:doc.add_heading(value,level-1)
            else:doc.add_paragraph(value)
            if level==2 and value=="Selected financial exhibits":
                for img in images:doc.add_picture(io.BytesIO(img),width=Inches(5.9))
        doc.save(target)
    elif fmt=="pdf":
        from reportlab.platypus import SimpleDocTemplate, Paragraph, PageBreak, Image
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.pagesizes import A4
        styles=getSampleStyleSheet()
        styles["BodyText"].fontSize=10
        styles["BodyText"].leading=14
        story=[]
        for level,value in data:
            if level==2 and value=="Disclaimer":story.append(PageBreak())
            story.append(Paragraph(html.escape(value),styles["Title" if level==1 else "Heading2" if level==2 else "BodyText"]))
            if level==2 and value=="Selected financial exhibits":
                for img in images:story.append(Image(io.BytesIO(img),width=425,height=150.52))
        SimpleDocTemplate(str(target),pagesize=A4,title="Equity research",invariant=1).build(story)
    elif fmt=="xlsx":
        import xlsxwriter
        with xlsxwriter.Workbook(str(target),{"strings_to_formulas":False,"strings_to_urls":False}) as wb:
            workbook_properties(wb)
            sheet=wb.add_worksheet("Selected Research")
            heading=wb.add_format({"bold":True,"font_color":"white","bg_color":"#182C40","text_wrap":True})
            body=wb.add_format({"text_wrap":True,"valign":"top"})
            sheet.set_column(0,0,115)
            sheet.hide_gridlines(2)
            i=0
            for level,value in data:
                if level==2 and value=="Disclaimer":
                    sheet=wb.add_worksheet("Disclaimer")
                    sheet.set_column(0,0,115);sheet.hide_gridlines(2);i=0
                if len(value)>32767:raise ValueError("Selected research paragraph exceeds Excel cell limit")
                sheet.write_string(i,0,value,heading if level else body)
                if level==2 and value=="Selected financial exhibits":
                    for j,img in enumerate(images):sheet.insert_image(i+j*18,2,"exhibit.png",{"image_data":io.BytesIO(img),"x_scale":.55,"y_scale":.55})
                sheet.set_row(i,min(400,max(25,16*(len(value)//95+1))))
                i+=1
    elif fmt=="pptx":
        from pptx import Presentation
        from pptx.util import Inches,Pt
        from pptx.dml.color import RGBColor
        prs=Presentation()
        office_properties(prs)
        prs.slide_width=Inches(13.33);prs.slide_height=Inches(7.5)
        # Keep the exact text order; chunk content rather than truncate.
        pending=[]
        def flush():
            if not pending:return
            slide=prs.slides.add_slide(prs.slide_layouts[6])
            frame=slide.shapes.add_textbox(Inches(.65),Inches(.55),Inches(12),Inches(6.3)).text_frame
            frame.word_wrap=True
            for i,(level,value) in enumerate(pending):
                para=frame.paragraphs[0] if i==0 else frame.add_paragraph()
                para.text=value;para.font.size=Pt(22 if level else 16)
                para.font.bold=bool(level);para.font.color.rgb=RGBColor.from_string("182C40")
                para.space_after=Pt(6)
            pending.clear()
        for level,value in data:
            if level:flush()
            if level==2 and value=="Selected financial exhibits":
                for img in images:
                    slide=prs.slides.add_slide(prs.slide_layouts[6]);slide.shapes.add_picture(io.BytesIO(img),Inches(.7),Inches(1.2),width=Inches(11.9))
            if value==DISCLAIMER:
                pending.append((0,value));flush();continue
            for part in textwrap.wrap(value,width=95,break_long_words=True,break_on_hyphens=False) or [""]:
                if len(pending)>=10:flush()
                pending.append((level,part))
        flush();prs.save(target)
    else:
        raise ValueError("Unsupported scoped export format")

def extract(target,fmt):
    if fmt=="markdown":
        return plain(target.read_text(encoding="utf-8"))
    if fmt=="html":
        from output_guard import ReportHTML
        parser=ReportHTML();parser.feed(target.read_text(encoding="utf-8").split("<body>",1)[1])
        return "\n".join(parser.parts)
    if fmt=="docx":
        from docx import Document
        return "\n".join(p.text for p in Document(target).paragraphs)
    if fmt=="pdf":
        from pypdf import PdfReader
        return "\n".join(p.extract_text() or "" for p in PdfReader(target).pages)
    if fmt=="pptx":
        from pptx import Presentation
        return "\n".join(shape.text for s in Presentation(target).slides for shape in s.shapes if shape.has_text_frame)
    if fmt=="xlsx":
        with ZipFile(target) as z:
            shared=ET.fromstring(z.read("xl/sharedStrings.xml"))
            values=["".join(x.itertext()) for x in shared.findall("{*}si")]
            names=ET.fromstring(z.read("xl/workbook.xml")).findall(".//{*}sheet")
            if [s.attrib["name"] for s in names]!=["Selected Research","Disclaimer"]:raise ValueError("Scoped disclosure sheet missing")
            sheets=[ET.fromstring(z.read("xl/worksheets/sheet"+str(i)+".xml")) for i in (1,2)]
            return "\n".join(values[int(v.text)] for sheet in sheets for c in sheet.findall(".//{*}c") for v in c.findall("{*}v") if c.attrib.get("t")=="s")
    raise ValueError("Unsupported scoped export format")

def compact(text):
    return re.sub(r"\s+","",text)

def verify_images(target,fmt,images):
    if not images:return
    from qualified_exhibits import expected_images,pixel_sha
    if fmt=="markdown":return
    if fmt=="html":
        raw=target.read_text(encoding="utf-8")
        found=[base64.b64decode(x,validate=True) for x in re.findall(r'data:image/png;base64,([A-Za-z0-9+/=]+)',raw)]
    elif fmt in ("docx","xlsx","pptx"):
        prefix={"docx":"word/media/","xlsx":"xl/media/","pptx":"ppt/media/"}[fmt]
        with ZipFile(target) as z:found=[z.read(n) for n in z.namelist() if n.startswith(prefix) and n.lower().endswith(".png")]
    elif fmt=="pdf":
        from pypdf import PdfReader
        found=[im.data for page in PdfReader(target).pages for im in page.images]
    else:raise ValueError("Unsupported chart artifact")
    if sorted(pixel_sha(img) for img in found)!=expected_images(images):raise ValueError("Selected exhibit image mismatch")

def verify(text,target,fmt,images=()):
    actual=extract(target,fmt)
    check_text(actual)
    if compact(plain(text))!=compact(actual):
        raise ValueError("Scoped artifact differs from selected report content")
    if "NO_RATING" in actual or compact(actual).count(compact(RESEARCH_NOTICE))!=1 or compact(DISCLAIMER) not in compact(actual):
        raise ValueError("Scoped artifact research notice or disclaimer mismatch")
    verify_images(target,fmt,images)

def export(text,target,fmt,images=()):
    target=Path(target)
    if fmt not in SUFFIX or target.suffix.lower()!=SUFFIX[fmt]:
        raise ValueError("Scoped output suffix does not match selected format")
    if target.exists():raise FileExistsError("Scoped report output already exists")
    target.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        stage=Path(tmp)/target.name
        render(text,stage,fmt,images)
        if fmt in ('docx','xlsx','pptx'):normalize_ooxml(stage)
        verify(text,stage,fmt,images)
        # Atomic no-clobber publication on the same filesystem.
        os.link(stage,target)
    return target
