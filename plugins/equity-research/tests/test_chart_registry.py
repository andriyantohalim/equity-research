import sys,unittest,json
from pathlib import Path
from dataclasses import asdict
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from chart_registry import spec

class ChartRegistryTests(unittest.TestCase):
    def test_factual_policy(self):
        self.assertTrue(spec("price-recent.png").factual_brief)
        self.assertTrue(spec("corporate-timeline.png").factual_brief)
        self.assertFalse(spec("corporate-event-returns.png").factual_brief)
        self.assertEqual(spec("corporate-acquisition-bridge-1.png").section,"Corporate Developments and Strategic Changes")
        self.assertFalse(spec("valuation-sensitivity.png").factual_brief)
        self.assertEqual(spec("financial-performance.png").section,"Fundamental Analysis")
    def test_unregistered_and_unsafe(self):
        for name in ("unknown.png","../price-risk.png","price-risk.svg"):
            with self.assertRaises(ValueError):
                spec(name)
    def test_schema(self):
        import jsonschema
        schema=json.loads((Path(__file__).resolve().parents[1]/"schemas/chart.schema.json").read_text())
        jsonschema.validate(asdict(spec("price-recent.png")),schema)
