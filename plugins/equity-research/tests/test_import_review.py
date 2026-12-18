import unittest
import sys
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from import_review import attach
from review_guard import payload
from guardrail_engine import canonical,load_policy
from thesis import fingerprint

class ReviewImportTests(unittest.TestCase):
    def test_external_signature_round_trip(self):
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        from test_thesis import ThesisTests
        key=Ed25519PrivateKey.generate()
        d=ThesisTests().fixture()
        d["investment_thesis"]["review"]={"status":"PASS","mode":"independent","fingerprint":fingerprint(d),"notes":"Test fixture"}
        ledger={"execution":{"researcher_id":"a","research_run_id":"run-a","tool_scope":"research_read_only"}}
        proposal=canonical(payload(d,ledger,load_policy(),"b","run-b","2026-01-06T00:00:00Z"))
        sig=key.sign(proposal)
        with patch("review_guard.public_key",return_value=key.public_key()):
            self.assertIn("review_attestation",attach(d,ledger,proposal,sig))
            self.assertNotIn("review_attestation",ledger)
            with self.assertRaises(ValueError): attach(d,ledger,proposal,b"0"*64)
            with self.assertRaises(ValueError): attach(d,{**ledger,"changed":True},proposal,sig)
            with self.assertRaises(ValueError): attach(d,ledger,proposal+b"\n",sig)
