import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from execution_claims import resolve,verify_claims
class ClaimsTests(unittest.TestCase):
    def test_pointer_scope(self):
        data={"data":[{"fcf":130}],"validation":{"count":1}}
        self.assertEqual(resolve(data,"/data/0/fcf"),130)
        for ptr in ("/validation/count","/data/00/fcf","/data/1/fcf","/data/0/../fcf","/data/0/nope"):
            with self.assertRaises(ValueError):resolve(data,ptr)
    def test_no_session_no_claim(self):
        with self.assertRaises((OSError,ValueError)):verify_claims("missing","missing",["fundamentals"],[{"command":"fundamentals","pointer":"/data/0/fcf","value":130}])
