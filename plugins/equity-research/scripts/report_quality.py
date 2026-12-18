"""Structural presentation checks; not a substitute for rendered visual review."""
from pathlib import Path

def inspect_artifact(path, fmt):
    path=Path(path)
    if fmt=="pdf":
        from pypdf import PdfReader
        reader=PdfReader(path);pages=reader.pages
        if not pages:
            raise ValueError("PDF has no pages")
        for n,page in enumerate(pages,1):
            if abs(float(page.mediabox.width)-595.28)>2 or abs(float(page.mediabox.height)-841.89)>2:
                raise ValueError(f"Unexpected PDF page size on page {n}")
            if not (page.extract_text() or "").strip():
                raise ValueError(f"No extractable text on PDF page {n}")
        from report_links import safe_url
        internal=external=0
        targets={p.indirect_reference.idnum for p in pages}
        for page in pages:
            for item in page.get('/Annots',[]):
                link=item.get_object()
                if link.get('/Subtype')!='/Link':continue
                action=link.get('/A',{})
                if action.get('/S')=='/URI':
                    if not safe_url(action.get('/URI','')):raise ValueError('Unsafe PDF external link')
                    external+=1
                else:
                    dest=link.get('/Dest',action.get('/D'))
                    if isinstance(dest,list):
                        if not dest or getattr(dest[0],'idnum',None) not in targets:raise ValueError('Broken PDF internal link')
                    elif str(dest) not in reader.named_destinations:raise ValueError('Unresolved PDF internal link')
                    internal+=1
        if not internal or not reader.outline:raise ValueError('PDF navigation or bookmarks missing')
        return {"format":fmt,"pages":len(pages),"embedded_images":sum(len(page.images) for page in pages),'internal_links':internal,'external_links':external,
                "checks":["A4 page size","extractable text","safe link destinations","PDF bookmarks"]}
    if fmt=='html':
        from html.parser import HTMLParser
        from report_links import safe_url
        class Links(HTMLParser):
            def __init__(self):super().__init__();self.anchors=set();self.links=[];self.images=0
            def handle_starttag(self,tag,attrs):
                a=dict(attrs)
                if 'id' in a:
                    if a['id'] in self.anchors:raise ValueError('Duplicate HTML anchor')
                    self.anchors.add(a['id'])
                if tag=='a' and 'href' in a:self.links.append(a['href'])
                if tag=='img' and a.get('src','').startswith('data:image/png;base64,'):self.images+=1
        parser=Links();parser.feed(path.read_text(encoding='utf-8'))
        for link in parser.links:
            if link.startswith('#'):
                if link[1:] not in parser.anchors:raise ValueError('Broken HTML internal link')
            elif not safe_url(link):raise ValueError('Unsafe HTML external link')
        if not parser.links:raise ValueError('HTML navigation missing')
        return {'format':fmt,'embedded_images':parser.images,'links':len(parser.links),'checks':['resolved internal links','safe external links']}
    if fmt=="pptx":
        from pptx import Presentation
        prs=Presentation(path)
        if not prs.slides:
            raise ValueError("Presentation has no slides")
        for i,slide in enumerate(prs.slides,1):
            for shape in slide.shapes:
                if shape.left<0 or shape.top<0 or shape.left+shape.width>prs.slide_width+100 or shape.top+shape.height>prs.slide_height+100:
                    raise ValueError(f"Shape outside slide bounds on slide {i}")
        return {"format":fmt,"slides":len(prs.slides),"checks":["shape geometry"]}
    return {"format":fmt,"checks":["existing export content verifier"]}

def inspect_chart(path):
    from PIL import Image
    with Image.open(path) as im:
        if im.format!="PNG" or min(im.size)<200:
            raise ValueError("Invalid chart PNG or undersized chart")
        dimensions=list(im.size)
        im.verify()
    with Image.open(path) as im:
        extrema=im.convert("RGB").getextrema()
        if all(lo==hi for lo,hi in extrema):
            raise ValueError("Chart is a uniform blank image")
    return {"file":Path(path).name,"pixels":dimensions,"checks":["PNG integrity","minimum dimensions","non-uniform pixels"]}

def receipt(exports,charts,errors):
    return {"version":1,"status":"partial" if errors else "structural_pass",
            "exports":exports,"charts":charts,"error_count":len(errors),
            "visual_review":"not_run","external_spreadsheet_recalculation":"not_run",
            "limitations":"Geometry and content checks do not prove absence of clipping, glyph problems, chart data errors or source inaccuracies."}

def exhibit_audit(images, reader):
    """Compare generated assets against the reader composition, not just file existence."""
    generated = [Path(p).name for p in images]
    selected = [Path(value).name for kind, _, value in reader if kind == "image"]
    if len(set(selected)) != len(selected) or not set(selected) <= set(generated):
        raise ValueError("Duplicate or unregistered reader exhibit")
    return {"generated": generated, "selected": selected,
            "not_selected": sorted(set(generated) - set(selected))}
