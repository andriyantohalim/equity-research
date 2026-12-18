"""Select whole evidence paragraphs, not arbitrary line fragments."""
from reader_layout import blocks
from report_model import FRONT
from report_links import registry

def plan(d,model,images):
    required=set(FRONT)|{'Company Overview','Sources','Disclaimer'}
    optional={'Market Snapshot','Reported Financials','Fundamental Analysis','Risk Considerations','Risk Analysis','Business Analysis','Industry Analysis','Competitive Analysis','Valuation Analysis','Corporate Developments and Strategic Changes'}
    selected=0;charts=0
    for kind,title,value in blocks(d,model,images):
        if kind=='image':
            if charts<4:
                charts+=1;yield kind,title,value
            continue
        if kind!='text' or title not in required|optional:continue
        if title=='Sources':
            refs=registry(d)
            value=[k+' | '+str(v.get('publisher',''))+' | '+str(v.get('date','')) for k,v in list(refs.items())[:7]]
            if len(refs)>7:value.append('Additional sources are indexed in the research evidence record.')
            yield kind,title,value or ['No source records supplied.'];continue
        if title in ('Research Conclusion','Disclaimer'):
            yield kind,title,value;continue
        if title not in required:
            if selected>=4:continue
            selected+=1
        keep=[];size=0
        for para in value:
            citations=getattr(para,'source_ids',())
            line=str(para)+(' (sources: '+', '.join(citations)+')' if citations else '')
            if len(line)+size>730 or len(keep)>=4:continue
            keep.append(line);size+=len(line)
        if len(keep)<len(value):keep.append('Selected findings only; consult the full evidence record for context.')
        if keep:yield kind,title,keep
