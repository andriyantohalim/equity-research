import sys,unittest,copy
from pathlib import Path
from unittest.mock import Mock
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"scripts"))
from research import read
from gap_recovery import recover
class GapRecoveryTests(unittest.TestCase):
    def test_bounded_and_identity(self):
        d=read(ROOT/"examples/synthetic.json");mock=Mock(return_value=None)
        out,r=recover(d,{"technical":mock})
        mock.assert_called_once()
        self.assertEqual(out,d)
        self.assertEqual(r["attempts"][0]["outcome"],"unavailable")
        bad=copy.deepcopy(d);bad["security"]["ticker"]="OTHER"
        with self.assertRaises(ValueError):recover(d,{"technical":lambda _:bad})
