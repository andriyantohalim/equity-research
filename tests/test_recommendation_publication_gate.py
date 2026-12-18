import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from recommendation_publication_gate import assess,REQUIRED
from package_public import allowed
class RecommendationGateTests(unittest.TestCase):
    def test_no_caller_approval_bypass(self):
        result=assess({k:'approved' for k in REQUIRED})
        self.assertEqual(result['publication_rating'],'NO_RATING')
        self.assertFalse(result['activation_supported'])
    def test_lab_excluded(self):
        for name in ('research_score_experiment.py','research_ranking_experiment.py','research_rating_experiment.py','recommendation_publication_gate.py'):
            self.assertFalse(allowed('scripts/'+name))
