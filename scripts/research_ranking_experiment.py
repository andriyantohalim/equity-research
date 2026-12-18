"""Fictional same-sector comparisons; intentionally excluded from the plugin."""
from research_score_experiment import score,FACTORS
SECTOR_WEIGHTS={
 'technology':dict(FACTORS),
 'industrial':dict(FACTORS,profitability=25,growth=10),
 'financial':dict(FACTORS,financial_health=25,valuation=15,growth=5),
 'property':dict(FACTORS,financial_health=20,momentum=0,growth=10),
}
def rank(fixtures):
    if not isinstance(fixtures,list) or not 2<=len(fixtures)<=100:raise ValueError('Two to 100 fictional peers required')
    sector=fixtures[0]['sector']
    if any(x['sector']!=sector for x in fixtures) or len({x['issuer'] for x in fixtures})!=len(fixtures):
        raise ValueError('Unique, same-sector fictional peers required')
    results=[score(x,SECTOR_WEIGHTS[sector]) for x in fixtures]
    eligible=sorted((x for x in results if x['score'] is not None),key=lambda x:(-x['score'],x['issuer']))
    for i,r in enumerate(eligible,1):
        r['rank']=eligible[i-2]['rank'] if i>1 and r['score']==eligible[i-2]['score'] else i
    return {'synthetic':True,'sector':sector,'ranked':eligible,'excluded':[x for x in results if x['score'] is None],
            'publication_rating':'NO_RATING','scope':'Methodology experiment; sector weights are illustrative and not calibrated.'}
