import sys,unittest,tempfile,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from chart_provenance import record,manifest,sources
class ChartProvenanceTests(unittest.TestCase):
    def test_bind_source_snapshot_and_file(self):
        d={"sources":[{"id":"p"},{"id":"other"}]}
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"price-recent.png";p.write_bytes(b"fixture")
            r=record(p,d,["p","p"])
            self.assertEqual(r["source_ids"],["p"])
            (p.parent/"chart-manifest.json").write_text(json.dumps(manifest(d,[r])))
            self.assertEqual(sources(p,d),["p"])
            with self.assertRaises(ValueError):sources(p,{"sources":[{"id":"p"}]})
            p.write_bytes(b"changed")
            with self.assertRaises(ValueError):sources(p,d)
    def test_no_unknown_source(self):
        with self.assertRaises(ValueError):record(Path("price-recent.png"),{"sources":[]},["x"])
