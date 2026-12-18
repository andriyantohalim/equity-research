import hashlib,os,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PublicFormat
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from review_guard import public_key,KEY_ENV,PIN_ENV
class ReviewAnchorTests(unittest.TestCase):
    def test_pinned_key_and_substitution(self):
        key=Ed25519PrivateKey.generate().public_key()
        other=Ed25519PrivateKey.generate().public_key()
        fingerprint=hashlib.sha256(key.public_bytes(Encoding.Raw,PublicFormat.Raw)).hexdigest()
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"public.pem";path.write_bytes(key.public_bytes(Encoding.PEM,PublicFormat.SubjectPublicKeyInfo))
            with patch.dict(os.environ,{KEY_ENV:str(path),PIN_ENV:fingerprint}):
                self.assertEqual(public_key().public_bytes(Encoding.Raw,PublicFormat.Raw),key.public_bytes(Encoding.Raw,PublicFormat.Raw))
                path.write_bytes(other.public_bytes(Encoding.PEM,PublicFormat.SubjectPublicKeyInfo))
                with self.assertRaises(ValueError):public_key()
            with patch.dict(os.environ,{KEY_ENV:str(path),PIN_ENV:""}):
                with self.assertRaises(ValueError):public_key()
    def test_relative_path_rejected(self):
        with patch.dict(os.environ,{KEY_ENV:"relative.pem",PIN_ENV:"a"*64}):
            with self.assertRaises(ValueError):public_key()
