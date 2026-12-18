import json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class PrivacyContractTests(unittest.TestCase):
    def test_draft_inventory_no_claimed_approval(self):
        d=json.loads((ROOT/"docs/privacy-data-flows.json").read_text())
        self.assertEqual(d["status"],"draft_review_required")
        self.assertEqual({r["id"] for r in d["flows"]},{"host","sec","cache","research","beta","ci"})
        for r in d["flows"]:
            self.assertIn(r["retention"],("host_policy","provider_policy","owner_pending"))
            self.assertTrue(r["control"])
        self.assertIn("not approved for publication",(ROOT/"docs/privacy-draft.md").read_text())
