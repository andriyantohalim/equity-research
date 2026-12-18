import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from equity_screener import screen
class ScreenTests(unittest.TestCase):
    def test_validation(self):
        with self.assertRaises(ValueError): screen([],[],"unknown")
        with self.assertRaises(ValueError): screen([], [{"metric":"roic","op":"lt","value":True}],"roic")
        self.assertEqual(screen([],[],"roic")["universe_count"],0)
