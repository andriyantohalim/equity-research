import base64
import importlib.util
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from review_guard import payload,review_guard
from guardrail_engine import canonical,load_policy
import test_thesis
from thesis import fingerprint

class ReviewGuardTests(unittest.TestCase):
    def test_no_self_approval(self):
        d=test_thesis.ThesisTests().fixture()
        test_thesis.ThesisTests().approve(d)
        self.assertTrue(review_guard(d,{"review_attestation":{}},load_policy()))
    @unittest.skipUnless(importlib.util.find_spec("cryptography"),"optional cryptography unavailable")
    def test_signed_binding_and_tamper(self):
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        key=Ed25519PrivateKey.generate()
        d=test_thesis.ThesisTests().fixture()
        d["investment_thesis"]["review"]={"status":"PASS","mode":"independent","fingerprint":fingerprint(d),"notes":"Controlled fixture"}
        ledger={"execution":{"researcher_id":"author","research_run_id":"a","tool_scope":"research_read_only"}}
        p=load_policy()
        a=payload(d,ledger,p,"reviewer","b","2026-01-06T00:00:00Z")
        ledger["review_attestation"]={**a,"signature":base64.b64encode(key.sign(canonical(a))).decode()}
        with patch("review_guard.public_key",return_value=key.public_key()):
            self.assertEqual(review_guard(d,ledger,p),[])
            ledger["extra"]="changed"
            self.assertTrue(review_guard(d,ledger,p))
            del ledger["extra"]
            d["investment_thesis"]["review"]["notes"]="changed"
            self.assertTrue(review_guard(d,ledger,p))
