import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import capability_gate as gate

class CapabilityGateTests(unittest.TestCase):
    def setUp(self):
        self.request=gate.configure("advanced_research",["balanced_thesis","scenarios"],"Synthetic issuer / 2025-01-01")
        self.ack={"notice_version":gate.NOTICE_VERSION,"request_sha256":gate.request_digest(self.request),"user_reply":gate.ACCEPT}

    def test_standard_and_advanced(self):
        standard=gate.configure("standard_research",["fundamentals"],"Synthetic issuer")
        self.assertEqual(gate.decide(standard)["status"],"permitted")
        self.assertEqual(gate.decide(self.request)["features"],[])
        self.assertEqual(gate.decide(self.request,self.ack)["status"],"permitted")

    def test_decline_ambiguous_or_forged_shape(self):
        for reply in ("yes","no","",True,gate.ACCEPT+" not"):
            self.assertEqual(gate.decide(self.request,{**self.ack,"user_reply":reply})["status"],"acknowledgement_required")
        self.assertEqual(gate.decide(self.request,{**self.ack,"accepted":True})["features"],[])

    def test_scope_features_and_notice_binding(self):
        for changed in ({**self.request,"scope":"Other issuer"},{**self.request,"features":["monte_carlo"]}):
            self.assertEqual(gate.decide(changed,self.ack)["features"],[])
        self.assertEqual(gate.decide(self.request,{**self.ack,"notice_version":"0"})["features"],[])

    def test_restricted_and_malformed(self):
        for feature in (*gate.LOCKED,"unknown",True,{},None):
            with self.assertRaises(ValueError):
                gate.configure("advanced_research",[feature],"Fixture")
        for profile in ("authorized_research",None,{}):
            with self.assertRaises(ValueError):
                gate.configure(profile,["fundamentals"],"Fixture")
        with self.assertRaises(ValueError):
            gate.configure("standard_research",["balanced_thesis"],"Fixture")

    def test_policy_missing_or_tampered(self):
        with tempfile.TemporaryDirectory() as tmp:
            policy=Path(tmp)/"policy.json"
            with patch.object(gate,"POLICY",policy):
                with self.assertRaises(OSError):
                    gate.decide(self.request,self.ack)
                policy.write_text("{}")
                with self.assertRaises(ValueError):
                    gate.decide(self.request,self.ack)
