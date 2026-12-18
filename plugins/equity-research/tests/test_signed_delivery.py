import sys,unittest
from pathlib import Path
from unittest.mock import patch
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from signed_delivery import Signer,TTL,verify_signature
class SignedTests(unittest.TestCase):
    def test_receipt_tamper_owner_and_expiry(self):
        clock=[1000];signer=Signer(Ed25519PrivateKey.generate(),clock=lambda:clock[0])
        result={"report_id":"a"*32,"artifact_sha256":"b"*64,"receipt_sha256":"c"*64,"bytes":10,"format":"pdf"}
        with patch("execution_receipt.execution_identity",return_value={"plugin_version":"test"}):
            envelope=signer.issue("alice","d"*32,result)
        self.assertEqual(signer.verify(envelope,"alice","d"*32,"a"*32)["bytes"],10)
        with self.assertRaises(ValueError):signer.verify(envelope,"bob","d"*32,"a"*32)
        with self.assertRaises(ValueError):verify_signature(dict(envelope,payload=dict(envelope["payload"],bytes=11)),signer.public,now=1000)
        clock[0]+=TTL
        with self.assertRaises(ValueError):signer.verify(envelope,"alice","d"*32,"a"*32)
