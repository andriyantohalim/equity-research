"""Controlled rich text and source links. Escape evidence text; never trust raw markup."""
import html
import re
from urllib.parse import urlsplit,parse_qsl

class RichText(str):
    def __new__(cls,text,source_ids=(),kind=None,anchor=None,url=None):
        obj=str.__new__(cls,text);obj.source_ids=tuple(source_ids);obj.kind=kind
        obj.anchor=anchor;obj.url=url;return obj

def anchor(title):return 'section-'+re.sub('[^a-z0-9]+','-',title.lower()).strip('-')

def safe_url(url):
    u=urlsplit(url)
    if u.scheme!='https' or not u.hostname or u.username or u.password:return None
    if any(re.search(r'token|secret|key|password|signature|auth|credential',k,re.I) for k,_ in parse_qsl(u.query,keep_blank_values=True)):return None
    return url

def registry(d):
    metadata=d.get('extensions',{}).get('report_sources',{})
    result={}
    for n,s in enumerate(d['sources'],1):
        meta=metadata.get(s['id'],{}) if isinstance(metadata,dict) else {}
        if not isinstance(meta,dict):meta={}
        host=urlsplit(s['url']).hostname or 'Source'
        title=meta.get('title') or s['id'].replace('_',' ').replace('-',' ').title()
        publisher=meta.get('publisher') or host
        locator=meta.get('locator') or ''
        # Metadata is presentation-only and cannot add an external target.
        result[s['id']]=dict(number=n,title=str(title),publisher=str(publisher),
            locator=str(locator),date=s.get('published_on') or 'Publication date unavailable',
            url=safe_url(s['url']),anchor='ref-'+str(n))
    return result

def coerce(text,refs):
    if isinstance(text,RichText):return text
    match=re.search(r'\s*\(sources: ([^)]+)\)\s*$',text)
    if match:
        ids=[x.strip() for x in match[1].split(',')]
        if ids and all(x in refs for x in ids):return RichText(text[:match.start()],ids)
    return RichText(text)

class Formatter:
    def __init__(self,d,medium):
        self.refs=registry(d);self.medium=medium;self.seen=set()

    def link(self,target,label):
        target=html.escape(target,quote=True);label=html.escape(label)
        if self.medium=='pdf':return '<link href="'+target+'" color="#167D77"><u>'+label+'</u></link>'
        return '<a href="'+target+'">'+label+'</a>'

    def mark(self,name):
        name=html.escape(name,quote=True)
        return '<a name="'+name+'"/>' if self.medium=='pdf' else '<span id="'+name+'"></span>'

    def paragraph(self,text):
        r=coerce(text,self.refs);raw=str(r);prefix=''
        if r.anchor:prefix+=self.mark(r.anchor)
        body=html.escape(raw)
        # Explicit emphasis comes from controlled semantic labels, not source HTML.
        labels=('Reported:','Calculation:','Interpretation:','Assumption:','Thesis:','Counter-thesis:','Evidence-strength rationale:','Bullish:','Bearish:')
        for label in labels:
            if raw.startswith(label):
                body='<b>'+html.escape(label)+'</b>'+html.escape(raw[len(label):]);break
        if r.kind=='assumption' or raw.startswith('Assumption:'):body='<i>'+body+'</i>'
        if r.url and safe_url(r.url):body=self.link(r.url,raw)
        citations=[]
        for sid in r.source_ids:
            if sid not in self.refs:raise ValueError('Unknown report citation')
            ref=self.refs[sid]
            if sid not in self.seen:
                prefix+=self.mark('cite-'+str(ref['number']));self.seen.add(sid)
            citations.append(self.link('#'+ref['anchor'],'['+str(ref['number'])+']'))
        if citations:body+=' '+ ' '.join(citations)
        return prefix+body

    def references(self,used_only=False):
        rows=[]
        for sid,ref in self.refs.items():
            if used_only and sid not in self.seen:continue
            text='['+str(ref['number'])+'] '+ref['publisher']+' | '+ref['title']+' | '+ref['date']
            if ref['locator']:text+=' | '+ref['locator']
            rows.append(RichText(text,anchor=ref['anchor'],url=ref['url']))
        return rows

def figure_sources(name,d):
    from pathlib import Path
    if isinstance(name,Path):
        from chart_provenance import sources
        return sources(name,d)
    if name.startswith('price-'):return sorted({r['source_id'] for r in d['prices']})
    if name.startswith(('financial-','cash-')):return sorted({r['source_id'] for r in d['financials'] if r['period_type']=='annual'})
    if name.startswith('valuation'):return sorted({s for v in d.get('valuation',[]) for s in v['source_ids']})
    if name.startswith('dividend-'):return d.get('dividend_analysis',{}).get('source_ids',[])
    if name.startswith('competitive-'):
        data=d.get('competitive_analysis',{});return sorted({s for r in data.get('observations',[])+data.get('peers',[]) for s in r['source_ids']})
    return []
