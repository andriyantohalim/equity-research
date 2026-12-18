import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from provider_options import options
class ProviderOptionsTests(unittest.TestCase):
    def test_selection_and_gap(self):
        inv=[dict(id="fixture",kind="structured",datasets=["prices"],authorized=True,read_only=True,instrument_only=True,contract_verified=True)]
        r=options(["prices","financials"],inv,discovery_status="partial")
        self.assertEqual(r["datasets"]["prices"]["selection"],"fixture")
        self.assertIsNotNone(r["datasets"]["financials"]["suggestion"])
        self.assertEqual(r["authorization"],"host_permissions_required")
        with self.assertRaises(ValueError):options(["prices"],inv,discovery_status="partial",public_only=True)
        self.assertIsNone(options(["prices"],inv,discovery_status="partial",public_only=True,allowed_ids=[])["datasets"]["prices"]["selection"])
