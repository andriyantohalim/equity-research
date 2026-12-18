import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from capability_gate import configure, decide, request_digest, NOTICE_VERSION, ACCEPT
from schema_validator import validate_contract

class ResearchConfigurationWorkflowTests(unittest.TestCase):
    def test_two_turn_protocol(self):
        pending=configure("advanced_research",["balanced_thesis","monte_carlo"],"SYNTHETIC | X | USD | 2025-01-01 | chat")
        self.assertFalse(validate_contract("research-preferences.schema.json",pending))
        self.assertEqual(decide(pending)["status"],"acknowledgement_required")
        ack={"notice_version":NOTICE_VERSION,"request_sha256":request_digest(pending),"user_reply":ACCEPT}
        self.assertFalse(validate_contract("acknowledgement.schema.json",ack))
        self.assertEqual(decide(pending,ack)["features"],["balanced_thesis","monte_carlo"])
        changed={**pending,"scope":pending["scope"]+" + PDF"}
        self.assertEqual(decide(changed,ack)["features"],[])
        with self.assertRaises(ValueError):
            decide({**pending,"features":["investment_rating"]},ack)

    def test_shared_host_contract(self):
        for path in ("skills/equity-research-orchestrator/SKILL.md","skills/equity-regulatory-guardrails/SKILL.md","com.github.copilot/agents/equity-researcher.agent.md","references/agent-workflow.md"):
            self.assertIn("research-configuration", (ROOT/path).read_text())
