import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from research_score_experiment import score,FACTORS
def fixture(n=1,value=80,sector='technology'):
    return dict(synthetic=True,issuer=f'FICTIONAL-{n}',sector=sector,factors={k:value for k in FACTORS})
class ScoreExperimentTests(unittest.TestCase):
    def test_exact_and_missing(self):
        f=fixture()
        self.assertEqual(score(f)['score'],80)
        f['factors']['growth']=None
        self.assertIsNone(score(f)['score'])
        self.assertEqual(score(f)['coverage_percent'],85)
    def test_real_and_invalid_weights_blocked(self):
        for f in (dict(fixture(),synthetic=False),dict(fixture(),issuer='NVDA')):
            with self.assertRaises(ValueError):score(f)
        with self.assertRaises(ValueError):score(fixture(),dict(FACTORS,growth=20))
