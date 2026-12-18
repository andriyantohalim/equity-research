"""Local simulated host-to-export workflow, no external provider calls."""
import sys,unittest,tempfile,zipfile,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from research import read
from provider_options import options
from host_ingestion import ingest
from guardrail_engine import digest
from acquisition_export import export
class ProviderPipelineE2E(unittest.TestCase):
    def test_authorized_handoff_and_export(self):
        packet=read(ROOT/'examples/synthetic.json')
        seed={k:packet[k] for k in ('security','as_of','synthetic','sources','price_basis')}
        seed.update(financials=[],prices=[])
        inventory=[dict(id='fixture',kind='structured',datasets=['prices','financials'],authorized=True,read_only=True,instrument_only=True,contract_verified=True)]
        discovered=options(['prices','financials','consensus'],inventory,discovery_status='complete')
        self.assertEqual(discovered['datasets']['prices']['selection'],'fixture')
        self.assertIsNone(discovered['datasets']['consensus']['selection'])
        rows=[dict(dataset=key,provider='fixture',packet=packet,packet_sha256=digest(packet)) for key in ('prices','financials')]
        snapshot,receipt=ingest(seed,inventory,rows)
        self.assertEqual(snapshot['financials'],packet['financials'])
        self.assertEqual(snapshot['prices'],packet['prices'])
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'acquisition.zip';export(snapshot,path)
            with zipfile.ZipFile(path) as z:
                self.assertEqual(digest(json.loads(z.read('research.json'))),receipt['snapshot_sha256'])
