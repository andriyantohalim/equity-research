import json,sys,tempfile,unittest
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"packaging"))
from signed_candidate import sign,verify,sha,key_fingerprint
class SignedCandidateTests(unittest.TestCase):
    def test_exact_inventory_signature(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);package=root/"candidate";package.mkdir()
            (package/"launcher").write_bytes(b"fixture")
            (package/"candidate-receipt.json").write_text(json.dumps({"status":"private_candidate","host_acceptance":"not_established","host":"openai","target":"darwin-arm64","members":{"launcher":sha(b"fixture")}}))
            key=Ed25519PrivateKey.generate();priv=root/"private.pem";pub=root/"public.pem"
            priv.write_bytes(key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
            pub.write_bytes(key.public_key().public_bytes(serialization.Encoding.PEM,serialization.PublicFormat.SubjectPublicKeyInfo))
            fingerprint=key_fingerprint(key.public_key());revision="a"*40
            self.assertEqual(sign(package,revision,priv,fingerprint)["status"],"signed_private_candidate")
            self.assertEqual(verify(package,pub,fingerprint,revision)["status"],"signature_verified_candidate")
            with self.assertRaises(ValueError):verify(package,pub,fingerprint,"b"*40)
            (package/"launcher").write_bytes(b"tampered")
            with self.assertRaises(ValueError):verify(package,pub,fingerprint,revision)
