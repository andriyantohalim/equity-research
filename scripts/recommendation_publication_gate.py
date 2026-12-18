"""Record outstanding review requirements; cannot enable ratings."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
REQUIRED=('qualified_legal_review','marketplace_policy_review','independent_methodology_validation','data_licensing_review','trusted_publication_control_review')
def assess(record=None):
    policy=json.loads((ROOT/'plugins/equity-research/policies/regulatory-content.json').read_text())
    if policy.get('scope')!='general_research_only' or any(policy.get(k) is not False for k in ('allow_investment_recommendations','allow_personalized_advice','allow_trade_execution')):
        raise ValueError('Unsafe distributed policy')
    return {'status':'blocked','publication_rating':'NO_RATING','activation_supported':False,
            'required_reviews':list(REQUIRED),'external_approval_verified':False,
            'scope':'Official plugin remains research only. Fictional methodology experiments are not distributed. No caller record or disclaimer enables publication.'}
