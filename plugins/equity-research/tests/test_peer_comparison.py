import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from peer_comparison import rank
class RankTests(unittest.TestCase):
    def test_rank(self):
        self.assertEqual(rank(2,[1,2,3]),50)
        self.assertEqual(rank(1,[2,3,4],True),100)
        self.assertIsNone(rank(1,[2,None,3]))
