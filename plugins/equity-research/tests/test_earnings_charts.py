import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from earnings_charts import validate,groups,chart_specs
class EarningsChartsTests(unittest.TestCase):
    def fixture(self):
        return {"as_of":"2026-12-12","security":{"currency":"USD"},"sources":[{"id":"p"}],
                "earnings_consensus":[{"id":"1","metric":"eps","period_end":"2026-09-30","released_on":"2026-10-25","consensus_on":"2026-10-24","actual":2,"consensus":1.9,"currency":"USD","basis":"GAAP diluted","source_ids":["p"]}]}
    def test_supported_and_missing(self):
        d=self.fixture()
        self.assertEqual(validate(d),[])
        self.assertEqual([n for n,_ in chart_specs(d,None,None,None)],["earnings-eps-consensus.png"])
        d["earnings_consensus"]=[]
        self.assertEqual(groups(d),{})
    def test_no_lookahead(self):
        d=self.fixture();d["earnings_consensus"][0]["consensus_on"]="2026-10-25"
        self.assertTrue(validate(d))
    def test_unknown_source(self):
        d=self.fixture();d["earnings_consensus"][0]["source_ids"]=["missing"]
        self.assertTrue(validate(d))
