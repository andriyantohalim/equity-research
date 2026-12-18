import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from execution_state import advance,require_complete,SESSION,REPORT
class StateMachineTests(unittest.TestCase):
    def test_order_and_terminal_failure(self):
        for seq in (SESSION,REPORT):
            history=[seq[0]]
            with self.assertRaises(ValueError):advance(history,seq[-1],seq)
            for item in seq[1:]:advance(history,item,seq)
            self.assertTrue(require_complete(history,seq))
            with self.assertRaises(ValueError):advance(history,seq[-1],seq)
            history=[seq[0]]
            advance(history,"blocked",seq)
            with self.assertRaises(ValueError):advance(history,seq[1],seq)
            with self.assertRaises(ValueError):require_complete(history,seq)
