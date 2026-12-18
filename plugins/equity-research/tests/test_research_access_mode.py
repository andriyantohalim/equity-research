import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from research_access_mode import assess_mode
class ResearchAccessModeTests(unittest.TestCase):
    def test_modes_never_override_policy(self):
        evidence={"financials":{"state":"observed","evidence":"fixture filing"}}
        for mode,expected in (("best_effort","limited"),("connected_provider","limited"),("verified","blocked")):
            result=assess_mode(mode,["financials","prices"],evidence)
            self.assertEqual(result["status"],expected)
            self.assertEqual(result["rating"],"NO_RATING")
            self.assertFalse(result["publication_approval"])
        with self.assertRaises(ValueError):assess_mode("verified",["prices"],{"prices":{"state":"verified","evidence":None}})
