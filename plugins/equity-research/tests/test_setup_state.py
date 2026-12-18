import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from setup_state import initial, transition, save, load

class StateTests(unittest.TestCase):
    def test_state_is_not_permission(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve()/"state"
            row=initial("a"*64,"b"*64)
            self.assertEqual(load(root,"a"*64,"b"*64)["state"],"not_configured")
            for state in ("discovering","qualifying","ready"):
                row=transition(row,state)
            save(root,row)
            self.assertTrue(load(root,"a"*64,"b"*64)["fresh_qualification_required"])
            self.assertEqual(load(root,"c"*64,"b"*64)["state"],"requalification_required")
            (root/"setup.json").write_text("bad")
            self.assertEqual(load(root,"a"*64,"b"*64)["state"],"repair_required")
    def test_skip_rejected(self):
        with self.assertRaises(ValueError):
            transition(initial("a"*64,"b"*64),"ready")
