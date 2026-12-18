import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from setup_providers import guide
from host_capabilities import template
class ProviderSetupTests(unittest.TestCase):
    def test_revoke_and_scope(self):
        host=template("codex")
        for k in ("skill_loading","policy_loading","authorized_data_provider"):
            host["capabilities"][k]={"status":"available","evidence":"fixture"}
        row={"id":"sample","kind":"primary","datasets":["financials"],"authorized":True,
             "read_only":True,"instrument_only":True,"contract_verified":True}
        inv={"discovery_status":"complete","inventory":[row]}
        self.assertEqual(guide(host,inv,["financials"])["datasets"]["financials"]["candidate_ids"],["sample"])
        self.assertEqual(guide(host,inv,["financials"],allowed_ids=[])["datasets"]["financials"]["candidate_ids"],[])
        row["authorized"]=False
        self.assertEqual(guide(host,inv,["financials"])["datasets"]["financials"]["candidate_ids"],[])
        self.assertFalse(guide(host,inv,["financials"])["authorization_granted"])
    def test_unknown_and_contradictory(self):
        self.assertEqual(guide(template("chatgpt"),{"discovery_status":"unsupported","inventory":[]},["prices"])["status"],"blocked")
        with self.assertRaises(ValueError):guide(template("codex"),{"discovery_status":"unsupported","inventory":[]},["private_holdings"])
