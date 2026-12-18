import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from onboarding import guide
from host_capabilities import template,CAPABILITIES

class OnboardingTests(unittest.TestCase):
    def test_unknown_host_capabilities_never_ready(self):
        for host in ("chatgpt","codex","copilot"):
            r=guide(host,"lookup")
            self.assertEqual(r["next_action"],"verify_installation_and_policy")
            self.assertEqual(r["rating"],"NO_RATING")
    def test_goal_and_observed_capabilities(self):
        obs=template("codex")
        for k in CAPABILITIES:obs["capabilities"][k]={"status":"available","evidence":"test fixture"}
        self.assertEqual(guide("codex","full",obs,{"profile":"dev","core_qualified":True})["next_action"],"start_selected_research")
        self.assertEqual(guide("codex","demo",obs)["next_action"],"use_approved_local_runtime")
        self.assertEqual(guide("codex","technical",obs)["next_action"],"offer_factual_brief_without_unverified_calculations")
        for k in ("web_search","authorized_data_provider"):obs["capabilities"][k]={"status":"unknown","evidence":""}
        self.assertEqual(guide("codex","lookup",obs)["next_action"],"supply_authorized_evidence_or_narrow_scope")
        with self.assertRaises(ValueError):guide("chatgpt","lookup",obs)
    def test_invalid_goal(self):
        with self.assertRaises(ValueError):guide("codex","trade")
