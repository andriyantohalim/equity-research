import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from peer_selection import validate_peers

class PeerSelectionTests(unittest.TestCase):
    def test_duplicate_and_purpose(self):
        subject={"ticker":"ABC","exchange":"NYSE"}
        p={"ticker":"XYZ","exchange":"NYSE","issuer":"Synthetic peer","reason":"Fixture", "relationship":"direct","purposes":["financial"],"source_ids":["s"]}
        self.assertFalse(validate_peers(subject,[p],{"s"}))
        self.assertTrue(validate_peers(subject,[p,p],{"s"}))
        self.assertTrue(validate_peers(subject,[{**p,"ticker":"abc","exchange":"nyse"}],{"s"}))
        self.assertTrue(validate_peers(subject,[{**p,"purposes":["unsupported"]}],{"s"}))
        self.assertTrue(validate_peers(subject,[p],set()))
