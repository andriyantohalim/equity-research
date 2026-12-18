import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from host_capabilities import template,route,CAPABILITIES

class HostCapabilityTests(unittest.TestCase):
    def test_unknown_is_not_available(self):
        for host in ("chatgpt","codex","copilot","other"):
            r=route(template(host),{"profile":"dev"})
            self.assertEqual(r["mode"],"blocked")
            self.assertFalse(r["can_export"])
    def test_observed_route_and_safe_fallback(self):
        t=template("codex")
        for k in CAPABILITIES:t["capabilities"][k]={"status":"available","evidence":"test-only observation"}
        self.assertEqual(route(t,{"profile":"full","core_qualified":True})["mode"],"full_runtime_candidate")
        self.assertFalse(route(t,{"profile":"skills_only"})["can_run_local_calculations"])
        self.assertFalse(route(t,{"profile":"full"})["can_run_local_calculations"])
        self.assertTrue(route(t,{"profile":"full","core_qualified":True,"export_qualified":True})["can_export"])
        self.assertFalse(route(t,{"profile":"full","core_qualified":True})["can_export"])
        t["capabilities"]["artifact_export"]={"status":"unavailable","evidence":"test denial"}
        self.assertFalse(route(t,{"profile":"full","core_qualified":True,"export_qualified":True})["can_export"])
        t["capabilities"]["policy_loading"]={"status":"unknown","evidence":""}
        self.assertEqual(route(t,{"profile":"full"})["rating"],"NO_RATING")
        self.assertEqual(route(t,{"profile":"full"})["mode"],"blocked")
    def test_evidence_required(self):
        t=template("chatgpt");t["capabilities"]["web_search"]["status"]="available"
        with self.assertRaises(ValueError):route(t,{"profile":"dev"})
