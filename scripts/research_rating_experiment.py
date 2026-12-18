"""Synthetic rating thresholds for methodology testing, never an official output."""
from fractions import Fraction
from research_score_experiment import score

def classify(fixture, *, observed_price, model_value, evidence_complete, risk_reviewed, sensitivity_stable):
    result=score(fixture)
    flags=(evidence_complete,risk_reviewed,sensitivity_stable)
    if any(type(x) is not bool for x in flags):raise ValueError('Explicit boolean laboratory gates required')
    if any(type(x) is not int or x<=0 for x in (observed_price,model_value)):
        raise ValueError('Positive integer fictional price inputs required')
    gap=Fraction(model_value,observed_price)-1
    candidate='NO_RATING'
    if all(flags) and result['score'] is not None:
        if gap>Fraction(30,100):candidate='STRONG_BUY'
        elif gap>=Fraction(15,100):candidate='BUY'
        elif gap>=Fraction(-15,100):candidate='HOLD'
        elif gap>=Fraction(-30,100):candidate='SELL'
        else:candidate='STRONG_SELL'
    return {'synthetic':True,'issuer':fixture['issuer'],'laboratory_candidate':candidate,'valuation_gap':float(gap),
            'publication_rating':'NO_RATING','scope':'Unvalidated fictional threshold experiment; not advice or an authorization mechanism.'}
