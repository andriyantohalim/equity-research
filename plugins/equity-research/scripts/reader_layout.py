"""Concise reader views of the canonical model. No new research or rating decisions."""
from report_model import FRONT, DETAIL, section_id, RESEARCH_NOTICE
from thesis import DISCLAIMER
from report_links import RichText

READER_NOTICE = RESEARCH_NOTICE

def money(value,currency='USD'):
    if value is None:return 'Unavailable'
    for scale,suffix in ((1e12,'tn'),(1e9,'bn'),(1e6,'m')):
        if abs(value)>=scale:return f'{currency} {value/scale:,.2f}{suffix}'
    return f'{currency} {value:,.2f}'

def percent(value):return 'Unavailable' if value is None else f'{value:.1%}'

def highlights(d):
    currency=d['security']['currency'];rows=[]
    if d.get('prices'):
        p=d['prices'][-1];rows.append(('Reference close | '+p['date'],RichText(money(p['close'],currency),[p['source_id']])))
    if d.get('financials'):
        r=d['financials'][-1];period=r['period_end']+' '+r['period_type']
        if r.get('revenue') is not None:rows.append(('Revenue | '+period,RichText(money(r['revenue'],currency),[r['source_id']])))
        fcf=r['cfo']-r['capex'] if r.get('cfo') is not None and r.get('capex') is not None else None
        if fcf is not None:rows.append(('Free cash flow | '+period,RichText(money(fcf,currency),[r['source_id']])))
    return rows

def distinct_claims(claims):
    """Collapse exact repeated wording only; preserve kinds, qualifiers and all source IDs."""
    result=[]
    index={}
    for claim in claims:
        key=(claim['kind'],claim['text'])
        if key in index:
            item=result[index[key]]
            item['source_ids']=list(dict.fromkeys(item['source_ids']+claim['source_ids']))
        else:
            index[key]=len(result)
            result.append(dict(claim,source_ids=list(claim['source_ids'])))
    return result

def sourced_claim(c):
    # Keep all supplied findings; never summarize by deleting qualifications.
    label={'fact':'Reported','assumption':'Assumption','estimate':'Calculation','opinion':'Interpretation'}[c['kind']]
    return RichText(label+': '+c['text'],c['source_ids'],kind=c['kind'])

def financial_table(d):
    rows=[['Fiscal year end','Revenue','Net income','Operating cash','Free cash flow']]
    for r in [r for r in d.get('financials',[]) if r['period_type']=='annual'][-5:]:
        fcf=r['cfo']-r['capex'] if r.get('cfo') is not None and r.get('capex') is not None else None
        rows.append([r['period_end'],*[money(v,d['security']['currency']) for v in (r.get('revenue'),r.get('net_income'),r.get('cfo'),fcf)]])
    return rows


def market_blocks(d):
    from market_dashboard import calculate
    m=calculate(d.get('prices',[]))
    if not m:
        return
    currency=d['security']['currency']
    yield 'text','Market Snapshot',[RichText(
        'Last supplied close: '+money(m['close'],currency)+' on '+m['date']+
        ' | Price basis: '+d['price_basis']+'. Session-count changes use closing prices; not independently verified current quotes.',
        m['source_ids'])]
    rows=[['Observed sessions','Close change']]
    rows.extend([str(n),percent(v)] for n,v in m['returns'].items())
    if len(rows)>1:
        yield 'table','Historical Close Changes',rows
    if m['range']:
        yield 'text','Trailing Observed Range',[RichText(
            'Last 252 observed sessions: '+money(m['range'][0],currency)+' to '+money(m['range'][1],currency),
            m['source_ids'])]

def factual_exhibits(images,section):
    from chart_registry import spec
    selected=[p for p in images if spec(p.name).factual_brief and spec(p.name).section==section]
    return sorted(selected,key=lambda p:(-spec(p.name).priority,p.name))

def brief_blocks(d,model,images):
    """A scoped factual note, never an incomplete investment thesis in disguise.

    Preserve supplied fact wording and qualifications. Detailed interpretations,
    models and exact evidence gaps remain in the canonical model and audit.
    """
    annual=[r for r in d.get('financials',[]) if r['period_type']=='annual']
    quarters=[r for r in d.get('financials',[]) if r['period_type']=='quarter']
    prices=d.get('prices',[])
    summary=[('SYNTHETIC DEMONSTRATION | ' if d.get('synthetic') else '')+'Company research note | '+d['as_of']]
    summary.extend(sourced_claim(c) for c in distinct_claims(d.get('executive_summary',[])) if c['kind']=='fact')
    scope=f"Scope: {len(annual)} annual periods, {len(quarters)} standalone quarters and {len(prices)} price sessions."
    if annual:scope+=' Annual history: '+annual[0]['period_end']+' to '+annual[-1]['period_end']+'.'
    if prices:scope+=' Price sample: '+prices[0]['date']+' to '+prices[-1]['date']+'.'
    scope+=' This is a limited factual note. A complete thesis, valuation, peer benchmark and risk review are outside its scope. Source accuracy has not been independently approved.'
    summary.append(scope)
    yield 'text','Executive Summary',summary
    yield from market_blocks(d)
    market=next((p for name in ('price-recent.png','price-technical.png') for p in images if p.name==name),None)
    if prices and market is not None:
        from market_coverage import coverage
        market_coverage=coverage(d)
        yield 'text','Market Price History',[RichText(
            'Historical '+d['price_basis']+' OHLCV, '+prices[0]['date']+' to '+prices[-1]['date']+
            '. '+str(market_coverage['sessions'])+' sessions; last supplied close is '+str(market_coverage['age_days'])+
            ' calendar days before the research cutoff. Latest exchange session not independently verified. '+
            'Indicators are omitted during their warm-up periods. This is historical evidence, not a forecast.',
            sorted({r['source_id'] for r in prices}))]
        yield 'image','Historical Candlestick Chart and Volume',market
        for img in images:
            if img.name=='price-recent-21.png':yield 'image','Last 21 Observed Daily Candles',img
        for img in images:
            if img.name=='price-benchmark.png':yield 'image','Historical Benchmark Comparison',img
        for img in factual_exhibits(images,'Risk Analysis'):
            yield 'image','Historical Drawdown and Volatility' if img.name=='price-risk.png' else 'Historical Price Change Distribution',img
    actual={section_id(s):s for s in d.get('sections',[]) if s.get('claims')}
    # Facts retain their complete qualifications; estimates only describe observed
    # financial performance. Never promote assumptions or opinions to facts.
    for ident,title in (('company','Company Overview'),('fundamental','Reported Financials'),
                        ('financial_health','Cash Flow and Reporting Controls'),('corporate_events','Corporate Developments and Strategic Changes'),('news','Material Developments')):
        claims=[c for c in distinct_claims(actual.get(ident,{}).get('claims',[])) if c['kind']=='fact' or (ident=='financial_health' and c['kind']=='estimate')]
        if claims:yield 'text',title,[sourced_claim(c) for c in claims]
        elif ident=='company':yield 'text',title,[d['security']['issuer']+' | '+d['security']['exchange']+' | '+d['security']['currency']]
        if ident=='company':
            for img in factual_exhibits(images,'Business Analysis'):
                yield 'image',img.stem.replace('-',' ').title(),img
        if ident=='corporate_events' and 'corporate_events' in d:
            from corporate_events import calculate
            result=calculate(d['corporate_events'])
            factual=[RichText(e['title']+' | '+e['status']+' | '+e['available_at'],e['source_ids']) for e in result['latest_events'] if e['materiality']!='low' and e['status'] not in ('rumor','disputed')]
            if factual:
                yield 'text','Dated Corporate Disclosures',factual
                timeline=next((p for p in images if p.name=='corporate-timeline.png'),None)
                if timeline is not None:yield 'image','Corporate Developments Timeline',timeline
        if ident=='fundamental':
            rows=financial_table(d)
            if len(rows)>1:
                yield 'table','Annual Financial Record',rows
                yield 'text','Financial Sources',[RichText('Reported annual figures; free cash flow equals operating cash flow less the supplied capital spending.',sorted({r['source_id'] for r in annual}))]
            if annual or quarters:
                for img in factual_exhibits(images,'Fundamental Analysis'):
                    yield 'image',img.stem.replace('-',' ').title(),img
        if ident=='news':
            for img in factual_exhibits(images,'News and Catalysts'):
                yield 'image',img.stem.replace('-',' ').title(),img
        if ident=='financial_health':
            if annual or quarters:
                for img in factual_exhibits(images,'Financial Health and Earnings Quality'):
                    yield 'image','Earnings and Cash Generation' if img.name=='cash-conversion.png' else img.stem.replace('-',' ').title(),img
    risks=distinct_claims(actual.get('risk',{}).get('claims',[]))
    if risks:yield 'text','Risk Considerations',[sourced_claim(c) for c in risks]
    yield 'text','Research Conclusion',[READER_NOTICE]
    yield 'text','Sources',[]
    yield 'text','Disclaimer',[DISCLAIMER]

def blocks(d,model,images):
    from research_completion import assess
    completion=assess(d)
    if model.get('reader_profile',completion['suggested_report'])=='brief':
        yield from brief_blocks(d,model,images)
        return
    currency=d['security']['currency'];by_title={s['title']:s['paragraphs'] for s in model['sections']}
    actual={section_id(s):s for s in d.get('sections',[]) if s.get('claims')}
    status='Company research | '+d['as_of']
    summary=[('SYNTHETIC DEMONSTRATION | ' if d.get('synthetic') else '')+d['security']['issuer']+' | '+d['security']['ticker']+' | '+d['as_of'],status]
    summary.extend(sourced_claim(c) for c in distinct_claims(d.get('executive_summary',[])))
    if not d.get('executive_summary'):summary.append('Overall findings were not supplied. The available calculations and evidence gaps follow.')
    missing=[r['section'].replace('_',' ') for r in completion['sections'] if r['status'] not in ('covered','not_applicable')]
    if missing:summary.append('Evidence gaps: '+', '.join(missing)+'. See Research Coverage for details.')
    yield 'text',FRONT[0],summary
    for title in FRONT[1:3]:
        paras=[p.replace('Thesis: Conditional research thesis: ','Thesis: ',1).replace('Counter-thesis: Counter-thesis: ','Counter-thesis: ',1) for p in by_title[title]]
        yield 'text',title,paras
    scenarios=['Conditional model estimates, not price forecasts. No scenario probabilities are assigned.']
    for v in model['valuation']:
        inp=next(x for x in d['valuation'] if x['name']==v['name'])
        scenarios.append(v['name'].title()+': '+money(v['per_share'],currency)+'/share; WACC '+percent(inp['wacc'])+'; terminal growth '+percent(inp['growth'])+'. (sources: '+', '.join(v['source_ids'])+')')
    if not model['valuation']:scenarios.append('Valuation scenarios were not supplied.')
    yield 'text',FRONT[3],scenarios
    conclusion=[READER_NOTICE,'Research horizon: 12 months; this is not a prediction of future returns.']
    price=d['prices'][-1] if d.get('prices') else None
    if price:conclusion.append('Reference close: '+money(price['close'],currency)+' on '+price['date']+'. (sources: '+price['source_id']+')')
    yield 'text',FRONT[4],conclusion
    yield from market_blocks(d)
    # Core section sequence is preserved, with empty optional diagnostics excluded.
    from report_charts import chart_section
    for ident,title,_ in DETAIL:
        supplied=actual.get(ident)
        if ident=='corporate_events' and 'corporate_events' in d:
            yield 'text',title,by_title[title]
        elif supplied:
            yield 'text',title,[sourced_claim(c) for c in distinct_claims(supplied['claims'])]
        elif ident=='company':
            yield 'text',title,['Verified issuer metadata: '+d['security']['issuer']+' | '+d['security']['exchange']+' | '+currency+'. Detailed business findings were not supplied.']
        elif ident=='fundamental' and d.get('financials'):
            yield 'text',title,['The financial observations below are available. Business interpretation and missing statement fields still need research.']
        elif ident=='financial_health' and d.get('financials'):
            yield 'text',title,['Cash generation is shown where income, operating cash flow and capital spending were supplied. Full accounting screens require additional verified fields.']
        elif ident=='business' and d.get('business_segments'):
            yield 'text',title,['Reported external revenue by supplied segments; coverage may be incomplete.']
        elif ident=='technical' and price:
            yield 'text',title,['Price sample: '+d['prices'][0]['date']+' to '+price['date']+'; '+str(len(d['prices']))+' observations; basis '+d['price_basis']+'. Missing warm-up indicators are omitted, not estimated. (sources: '+', '.join(sorted({r['source_id'] for r in d['prices']}))+')']
        elif ident=='valuation' and model['valuation']:
            yield 'text',title,['Values below are conditional on the supplied assumptions. They do not establish a current market enterprise value or a future share price.']
        elif ident=='news' and d.get('events'):
            yield 'text',title,['Dated supplied events provide context, not evidence of a causal price reaction.']
        elif ident=='macro' and d.get('macro_observations'):
            yield 'text',title,['Historical supplied economic observations; association with company performance is not established.']
        elif ident=='risk' and price:
            yield 'text',title,['A complete risk narrative was not supplied. Historical price volatility and drawdown do not predict future loss.']
        elif ident.startswith('advanced_') and any(chart_section(p.name)==title for p in images):
            yield 'text',title,['Supplementary source-linked calculation; see exhibit and supporting model.']
        elif ident=='dividend' and any(chart_section(p.name)==title for p in images):
            yield 'text',title,['Historical supplied cash distributions; not a prediction of future payments.']
        else:continue
        if ident=='fundamental':
            annual=[r for r in d['financials'] if r['period_type']=='annual']
            if annual:
                rows=[['Fiscal year end','Revenue','Net income','Operating cash','Free cash flow']]
                for r in annual:
                    fcf=r.get('cfo')-r['capex'] if r.get('cfo') is not None and r.get('capex') is not None else None
                    rows.append([r['period_end'],*[money(v,currency) for v in (r.get('revenue'),r.get('net_income'),r.get('cfo'),fcf)]])
                yield 'table','Growth and cash generation',rows
        if ident=='valuation' and model['valuation']:
            rows=[['Scenario','DCF enterprise value','Equity value','Value/share']]
            rows.extend([v['name'].title(),money(v['enterprise_value'],currency),money(v['equity_value'],currency),money(v['per_share'],currency)] for v in model['valuation'])
            yield 'table','Conditional valuation comparison',rows
            yield 'text','Model assumptions',[v['name'].title()+': '+v['assumption_note']+' (sources: '+', '.join(v['source_ids'])+')' for v in model['valuation']]
        from report_charts import chart_section
        for img in images:
            if chart_section(img.name)==title:
                yield 'image',img.stem.replace('-',' ').title(),img
            elif ident=='financial_health' and img.name=='cash-conversion.png':
                yield 'image','Earnings and cash generation',img
    yield 'table','Research Coverage',[['Research area','Evidence status','Remaining evidence']]+[[r['section'].replace('_',' ').title(),r['status'].replace('_',' '),' '.join(r['gaps']) or 'Review sources and freshness.'] for r in completion['sections']]
    t=d.get('investment_thesis',{})
    if t.get('limitations'):yield 'text','Research limitations',[p.replace(' NO_RATING applies throughout.','') for p in t['limitations']]
    # No gate diagnostics are discarded: exact output is in report-model.json and audit.
    yield 'text','Method and review',['One research snapshot supplies all figures. Reported facts, calculations, assumptions and interpretation are labelled.',
        'No independent approval is implied. See completion.json, report-model.json and research-audit.json for detailed evidence and publication checks.',
        'Full forecast schedules and sensitivity grids remain in calculation outputs and the workbook when requested.']
    yield 'text','Sources',by_title['Sources']
    yield 'text','Disclaimer',[DISCLAIMER]
