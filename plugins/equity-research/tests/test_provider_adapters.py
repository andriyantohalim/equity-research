import sys,unittest
from pathlib import Path
from unittest.mock import Mock
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from provider_adapters import Binding,acquire,supplied_file
from research import read
from acquisition_fallback import ProviderUnavailable
from guardrail_engine import digest

class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.packet=read(ROOT/"examples/synthetic.json")
        self.seed={k:self.packet[k] for k in ("security","as_of","sources","price_basis","synthetic")}
        self.seed.update(financials=[],prices=[])
        def row(id,kind,authorized=True):
            return dict(id=id,kind=kind,datasets=["prices"],authorized=authorized,read_only=True,instrument_only=True,contract_verified=True)
        self.inventory=[row("preferred","structured"),row("file","user_supplied"),row("denied","structured",False)]
    def test_denial_and_file_fallback(self):
        preferred=Mock(side_effect=ProviderUnavailable("access_denied","fixture denial"))
        packet,receipt=acquire(self.seed,self.inventory,[Binding("preferred","prices",preferred),supplied_file("file","prices",ROOT/"examples/synthetic.json")],datasets=["prices"])
        preferred.assert_called_once()
        self.assertEqual(packet["prices"],self.packet["prices"])
        self.assertEqual(receipt["observed_packet_hashes"],[dict(provider="file",dataset="prices",packet_sha256=digest(self.packet))])
        self.assertEqual(receipt["datasets"]["prices"]["attempts"][0]["outcome"],"access_denied")
    def test_unauthorized_never_called(self):
        callback=Mock()
        with self.assertRaises(ValueError):acquire(self.seed,self.inventory,[Binding("denied","prices",callback)],datasets=["prices"])
        callback.assert_not_called()
    def test_integrity_failure_does_not_fallback(self):
        bad=dict(self.packet,as_of="2026-01-06")
        fallback=Mock(return_value=self.packet)
        with self.assertRaises(ValueError):
            acquire(self.seed,self.inventory,[Binding("preferred","prices",lambda:bad),Binding("file","prices",fallback)],datasets=["prices"])
        fallback.assert_not_called()
