import unittest
from test_research_score_experiment import fixture
from research_ranking_experiment import rank
class RankingExperimentTests(unittest.TestCase):
    def test_ties_and_missing(self):
        rows=[fixture(1,80),fixture(2,80),fixture(3,50),fixture(4,90)]
        rows[3]['factors']['growth']=None
        result=rank(rows)
        self.assertEqual([r['rank'] for r in result['ranked']],[1,1,3])
        self.assertEqual(len(result['excluded']),1)
    def test_no_mixed_sector(self):
        with self.assertRaises(ValueError):rank([fixture(),fixture(2,sector='industrial')])
