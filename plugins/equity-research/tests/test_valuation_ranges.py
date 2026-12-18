import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from valuation_charts import conditional_ranges
class ValuationRangesTests(unittest.TestCase):
    def test_only_valid_sensitivity_cells(self):
        v={"name":"base","source_ids":["p"],"sensitivity":[{"per_share":None},{"per_share":12},{"per_share":4}]}
        self.assertEqual(conditional_ranges([v]),[("base",4,12,["p"])])
        self.assertEqual(conditional_ranges([dict(v,sensitivity=[])]),[])
