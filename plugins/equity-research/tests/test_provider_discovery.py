import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from provider_discovery import discover

def fixture(**kw):
    return dict(id="fixture-market",kind="structured",datasets=["prices"],authorized=True,
                read_only=True,instrument_only=True,contract_verified=True)|kw

class ProviderDiscoveryTests(unittest.TestCase):
    def test_use_visible_authorized_only(self):
        r=discover(["prices","financials"],[fixture(),fixture(id="unsafe",read_only=False)],discovery_status="complete")
        self.assertEqual(r["datasets"]["prices"]["candidate_ids"],["fixture-market"])
        self.assertEqual(r["datasets"]["financials"]["status"],"not_visible")
    def test_absence_is_not_disconnection(self):
        for status,expected in (("partial","unknown"),("unsupported","discovery_unsupported")):
            self.assertEqual(discover(["prices"],[],discovery_status=status)["datasets"]["prices"]["status"],expected)
    def test_unsafe_and_allowlist(self):
        for inventory,allowed in (([fixture(authorized=False)],None),([fixture()],[])):
            row=discover(["prices"],inventory,discovery_status="complete",allowed_ids=allowed)["datasets"]["prices"]
            self.assertTrue(row["notify"])
            self.assertEqual(row["candidate_ids"],[])
        with self.assertRaises(ValueError):
            discover(["prices"],[fixture()],discovery_status="unsupported")
