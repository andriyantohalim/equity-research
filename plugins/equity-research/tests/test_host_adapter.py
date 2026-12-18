import sys,unittest
from pathlib import Path
from unittest.mock import Mock
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from host_adapter import HostAdapter,unavailable
from host_capabilities import template
from guardrail_engine import digest

class HostAdapterTests(unittest.TestCase):
    def test_unknown_hosts_never_gain_permissions(self):
        for host in ("chatgpt","codex","copilot","other"):
            result=unavailable(host).capture()
            self.assertEqual(result["host_acceptance"],"not_established")
            self.assertEqual(result["observation_sha256"],digest(result["observations"]))
            self.assertTrue(all(x["status"]=="discovery_unsupported" for x in result["discovery"]["datasets"].values()))
    def test_inventory_contradiction(self):
        t=template("copilot")
        inventory={"discovery_status":"complete","inventory":[dict(id="fixture",kind="structured",datasets=["prices"],authorized=True,read_only=True,instrument_only=True,contract_verified=True)]}
        observe=Mock(return_value=t)
        get=Mock(return_value=inventory)
        with self.assertRaises(ValueError):HostAdapter("copilot",observe,get).capture()
        t["capabilities"]["authorized_data_provider"]={"status":"available","evidence":"synthetic observation"}
        result=HostAdapter("copilot",observe,get).capture()
        self.assertEqual(result["discovery"]["datasets"]["prices"]["candidate_ids"],["fixture"])
        with self.assertRaises(ValueError):HostAdapter("codex",observe,get).capture()
