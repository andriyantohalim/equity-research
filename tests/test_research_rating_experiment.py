import unittest
from test_research_score_experiment import fixture
from research_rating_experiment import classify
class RatingExperimentTests(unittest.TestCase):
    def test_boundaries_and_gate(self):
        flags=dict(evidence_complete=True,risk_reviewed=True,sensitivity_stable=True)
        for value,expected in [(131,'STRONG_BUY'),(130,'BUY'),(115,'BUY'),(100,'HOLD'),(85,'HOLD'),(84,'SELL'),(70,'SELL'),(69,'STRONG_SELL')]:
            r=classify(fixture(),observed_price=100,model_value=value,**flags)
            self.assertEqual(r['laboratory_candidate'],expected)
            self.assertEqual(r['publication_rating'],'NO_RATING')
        flags['risk_reviewed']=False
        self.assertEqual(classify(fixture(),observed_price=100,model_value=140,**flags)['laboratory_candidate'],'NO_RATING')
