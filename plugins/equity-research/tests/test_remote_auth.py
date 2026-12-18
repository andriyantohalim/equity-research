import hashlib,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from remote_auth import Registry,Partition,principal
class AuthTests(unittest.TestCase):
    def test_token_and_cross_principal_denial(self):
        registry=Registry({"a":hashlib.sha256(b"a"*43).hexdigest(),"b":hashlib.sha256(b"b"*43).hexdigest()})
        self.assertEqual(registry.authenticate(b"Bearer "+b"a"*43),"a")
        self.assertIsNone(registry.authenticate(b"Bearer "+b"c"*43))
        self.assertIsNone(registry.authenticate(b"Bearer short"))
        apps=Partition(registry);self.addCleanup(apps.close)
        with self.assertRaises(ValueError):apps.create_research_session()
        token=principal.set("a")
        try:key=apps.create_research_session()["session"]
        finally:principal.reset(token)
        token=principal.set("b")
        try:
            with self.assertRaises(ValueError):apps.get_research_session(key)
        finally:principal.reset(token)
