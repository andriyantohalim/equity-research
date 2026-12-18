"""Repository-only fictional scoring experiment. Not a distributed research capability."""
from fractions import Fraction
import re

FACTORS={'profitability':20,'growth':15,'valuation':20,'financial_health':10,'competitive_advantage':10,'capital_allocation':10,'momentum':5,'risk':10}
def score(fixture,weights=None):
    if set(fixture)!={'synthetic','issuer','sector','factors'} or fixture['synthetic'] is not True or not re.fullmatch(r'FICTIONAL-[0-9]{1,4}',fixture['issuer']):
        raise ValueError('Fictional laboratory fixture required')
    if fixture['sector'] not in ('industrial','technology','financial','property'):
        raise ValueError('Unsupported laboratory sector')
    weights=FACTORS if weights is None else weights
    if set(weights)!=set(FACTORS) or any(type(v) is not int or v<0 for v in weights.values()) or sum(weights.values())!=100:
        raise ValueError('Weights must cover all factors and sum to 100')
    factors=fixture['factors']
    if set(factors)-set(weights):raise ValueError('Unknown factor')
    missing=[];total=Fraction(0);coverage=0;contributions={}
    for k,w in weights.items():
        val=factors.get(k)
        if val is None:
            if w:missing.append(k)
            continue
        if type(val) is not int or not 0<=val<=100:raise ValueError('Normalized integer fixture score required')
        total+=Fraction(w*val,100);coverage+=w;contributions[k]=float(Fraction(w*val,100))
    return {'synthetic':True,'issuer':fixture['issuer'],'sector':fixture['sector'],'weights':dict(weights),
            'score':float(total) if not missing else None,'coverage_percent':coverage,'missing':missing,
            'contributions':contributions,'publication_rating':'NO_RATING',
            'methodology':'Unvalidated fictional normalized factors; no real-company application or predictive claim.'}
