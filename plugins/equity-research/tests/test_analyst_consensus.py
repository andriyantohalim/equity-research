import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from analyst_consensus import calculate
from research import read
class ConsensusTests(unittest.TestCase):
    def test_observations(self):
        d=read(Path(__file__).resolve().parents[1]/"examples/synthetic.json")
        day=d["as_of"]
        r=dict(observed_on=day,forecast_period_end=day,metric="eps",currency=d["security"]["currency"],basis="reported",estimates=[1,2,3],source_ids=[d["sources"][0]["id"]])
        self.assertEqual(calculate(d,[r])["observations"][0]["median"],2)
        with self.assertRaises(ValueError): calculate(d,[r,r])
