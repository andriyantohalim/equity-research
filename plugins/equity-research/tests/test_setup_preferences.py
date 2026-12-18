import sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from setup_preferences import DEFAULT,load,save,validate
class PreferencesTests(unittest.TestCase):
    def test_roundtrip_and_safe_defaults(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve()/"state"
            self.assertEqual(load(root),DEFAULT)
            self.assertFalse(root.exists())
            row=dict(DEFAULT,research_scope="offer_advanced",formats=["html","pdf"])
            self.assertEqual(save(root,row),load(root))
            self.assertNotIn("approval",load(root))
            (root/"preferences.json").write_text("invalid")
            with self.assertRaises(ValueError):load(root)
    def test_reject_extra_and_unknown(self):
        for row in (dict(DEFAULT,approval=True),dict(DEFAULT,execution="remote"),dict(DEFAULT,formats=["pdf","pdf"])):
            with self.assertRaises(ValueError):validate(row)
