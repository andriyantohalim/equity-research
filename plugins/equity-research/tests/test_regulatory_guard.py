import sys
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from regulatory_guard import check_text
from research import read
from report_model import build_report
from qualitative_contracts import build_result

class RegulatoryGuardTests(unittest.TestCase):
    def test_direct_and_indirect_advice(self):
        for text in ("Investors should accumulate shares at the current price.",
                     "NVDA represents an attractive investment opportunity.",
                     "Buy NVDA now.", "This is suitable for your retirement.",
                     "Our rating: BUY", "Stop loss: $90", "Buy the dip."):
            with self.subTest(text=text), self.assertRaises(ValueError):
                check_text(text)
    def test_factual_analytics(self):
        for text in ("The RSI was 68.", "The base DCF scenario is 20% above the reference price.",
                     "Reported analyst consensus: 12 buy ratings and 4 hold ratings.",
                     "The company announced share buybacks.", "Revenue grew 8%."):
            check_text(text)
    def test_embedded_report_and_qualitative_advice(self):
        d=read(Path(__file__).resolve().parents[1]/"examples/synthetic.json")
        d["executive_summary"]=[{"text":"Investors should buy shares today.","kind":"opinion","source_ids":["fixture"]}]
        with self.assertRaisesRegex(ValueError,"Advisory content"):
            build_report(d)
        d["sections"]=[{"section_id":"business","title":"Business Analysis","claims":[{"text":"Buy the dip.","kind":"opinion","source_ids":["fixture"]}]}]
        with self.assertRaisesRegex(ValueError,"Advisory content"):
            build_result(d,"business-analysis")
    def test_missing_policy(self):
        with patch("regulatory_guard.POLICY",Path("/nonexistent/regulatory-content.json")):
            with self.assertRaises(OSError):
                check_text("Revenue rose")

    def test_invalid_policy(self):
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"policy.json"
            p.write_text(json.dumps({"version":1,"scope":"general_research_only","allow_investment_recommendations":True}))
            with patch("regulatory_guard.POLICY",p), self.assertRaises(ValueError):
                check_text("Revenue rose")
