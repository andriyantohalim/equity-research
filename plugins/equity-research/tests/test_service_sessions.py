import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from service_sessions import Sessions
from service_contracts import MAX_SESSIONS
class SessionTests(unittest.TestCase):
    def test_isolation_capacity_and_cleanup(self):
        store=Sessions();other=Sessions();self.addCleanup(store.close);self.addCleanup(other.close)
        key=store.create();self.assertEqual(store.summary(key)["state"],"empty")
        self.assertNotIn("folder",store.summary(key))
        for bad in ("../",key):
            with self.assertRaises(ValueError):other.get(bad)
        for _ in range(MAX_SESSIONS-1):store.create()
        with self.assertRaises(ValueError):store.create()
        root=store.root;store.close();self.assertFalse(root.exists())
