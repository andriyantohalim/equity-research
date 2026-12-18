import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research import read
from service_ingestion import combine,ingest
from service_sessions import Sessions
class IngestTests(unittest.TestCase):
    def test_supplied_packets_and_immutable_snapshot(self):
        packet=read(ROOT/"examples/synthetic.json")
        seed={k:packet[k] for k in ("security","as_of","sources","price_basis","synthetic")}
        seed.update(financials=[],prices=[])
        snapshot,receipt=combine(seed,{"financials":packet,"prices":packet})
        self.assertEqual(snapshot["financials"],packet["financials"])
        self.assertEqual(snapshot["prices"],packet["prices"])
        self.assertFalse(receipt["live_provider_access"])
        store=Sessions();self.addCleanup(store.close);row=store.get(store.create())
        ingest(row,snapshot,receipt)
        with self.assertRaises(ValueError):ingest(row,packet)
    def test_reject_mismatched_identity(self):
        packet=read(ROOT/"examples/synthetic.json")
        seed={k:packet[k] for k in ("security","as_of","sources","price_basis","synthetic")}
        seed.update(financials=[],prices=[])
        with self.assertRaises(ValueError):combine(seed,{"financials":dict(packet,as_of="2026-01-06")})
