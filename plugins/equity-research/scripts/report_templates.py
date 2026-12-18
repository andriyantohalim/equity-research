"""Load bundled presentation-only resources; never load user-supplied templates."""
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[1]/"templates"/"institutional"

def layout():
    return json.loads((ROOT/"layouts.json").read_text(encoding="utf-8"))

def html_document(**context):
    try:
        from jinja2 import Environment, FileSystemLoader, StrictUndefined
        from markupsafe import Markup
    except ImportError:
        return portable_html(**context)
    env=Environment(loader=FileSystemLoader(str(ROOT)),autoescape=True,undefined=StrictUndefined)
    css=Markup((ROOT/"report.css").read_text(encoding="utf-8"))
    return env.get_template("report.html.j2").render(css=css,**context)

def portable_html(issuer,label,blocks,front_count,cards=(),price_explorer=""):
    """Safe HTML fallback when optional Jinja is absent; never accept raw source HTML."""
    from html import escape as esc
    chunks=['<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Equity research</title>',
        '<meta name="viewport" content="width=device-width, initial-scale=1"><style>',
        (ROOT/'report.css').read_text(),'</style></head><body><header><div class="eyebrow">Equity research</div><h1>'+esc(issuer)+'</h1><p>'+esc(label)+'</p></header>']
    chunks.append('<nav aria-label="Report sections">'+''.join('<a href="#'+esc(b['anchor'],quote=True)+'">Go to '+esc(b['title'])+'</a>' for b in blocks if b['kind']=='text')+'</nav>')
    figures=[b for b in blocks if b['kind']=='image']
    if figures:chunks.append('<nav>'+''.join('<a href="#'+esc(b['anchor'],quote=True)+'">'+esc(b['title'])+'</a>' for b in figures)+'</nav>')
    if cards:
        chunks.append('<div class="kpi-grid">'+''.join('<div class="kpi">'+esc(c['label'])+'<strong>'+c['html']+'</strong></div>' for c in cards)+'</div>')
    for i,b in enumerate(blocks):
        chunks.append('<section id="'+esc(b.get('anchor','section-'+str(i)),quote=True)+'"><h2>'+esc(b['title'])+'</h2>')
        if b['kind']=='text':chunks.extend('<p>'+(p['html'] if isinstance(p,dict) else esc(p))+'</p>' for p in b['value'])
        elif b['kind']=='table':
            chunks.append('<div class="table-wrap"><table>')
            for n,row in enumerate(b['value']):
                cell='th' if n==0 else 'td'
                chunks.append('<tr>'+''.join('<'+cell+'>'+esc(c['text'])+'</'+cell+'>' for c in row)+'</tr>')
            chunks.append('</table></div>')
        else:chunks.append('<img alt="'+esc(b['title'])+'" src="data:image/png;base64,'+esc(b['value'],quote=True)+'"><p class="caption">'+b.get('caption','')+'</p>')
        if b['title']=='Market Snapshot':chunks.append(price_explorer)
        chunks.append('</section>')
    return ''.join(chunks)+'</body></html>'
