import copy,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research import read
from guardrail_engine import digest
from host_ingestion import ingest
class HostIngestionTests(unittest.TestCase):
    def test_canonical_handoff_and_tamper(self):
        packet=read(ROOT/"examples/synthetic.json")
        seed=copy.deepcopy(packet)
        seed["financials"]=[]
        seed["prices"]=[]
        seed={k:seed[k] for k in ("security","as_of","synthetic","sources","financials","prices","price_basis")}
        inventory=[dict(id="fixture",kind="structured",datasets=["financials"],authorized=True,read_only=True,instrument_only=True,contract_verified=True)]
        row=dict(dataset="financials",provider="fixture",packet=packet,packet_sha256=digest(packet))
        result,receipt=ingest(seed,inventory,[row])
        self.assertEqual(result["financials"],packet["financials"])
        self.assertEqual(receipt["snapshot_sha256"],digest(result))
        self.assertEqual(receipt["verification"],"not_independently_verified")
        row["packet_sha256"]="0"*64
        with self.assertRaises(ValueError):ingest(seed,inventory,[row])
