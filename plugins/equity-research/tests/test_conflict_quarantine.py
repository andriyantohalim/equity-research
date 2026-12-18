import sys,unittest,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"scripts"))
from research import read,fundamentals
from conflict_quarantine import quarantine
from data_provider import execute_local
from acquisition_fallback import ProviderUnavailable
class ConflictRecoveryTests(unittest.TestCase):
    def test_conflict_blocks_only_dependents(self):
        d=read(ROOT/"examples/synthetic.json");c=copy.deepcopy(d)
        c["financials"][0]["revenue"]+=10
        out,r=quarantine(d,c)
        self.assertEqual(len(r["conflicts"]),1)
        self.assertIsNone(out["financials"][0]["revenue"])
        self.assertIsNone(fundamentals(out)[0]["gross_margin"])
        self.assertEqual(fundamentals(out)[0]["fcf"],fundamentals(d)[0]["fcf"])
        self.assertNotIn("valuation",out)
    def test_denial_then_success(self):
        def provider(id):return dict(id=id,kind="structured",datasets=["prices"],authorized=True,read_only=True,instrument_only=True,contract_verified=True)
        def denied():raise ProviderUnavailable("access_denied","fixture denial")
        value,receipt=execute_local("prices",[provider("a"),provider("b")],{"a":denied,"b":lambda:[1]},lambda v:None)
        self.assertEqual(value,[1])
        self.assertEqual([a["outcome"] for a in receipt["attempts"]],["access_denied","success"])
