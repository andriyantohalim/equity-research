import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from report_quality import exhibit_audit

class ExhibitAuditTests(unittest.TestCase):
    def test_generated_vs_selected(self):
        a,b=Path("a.png"),Path("b.png")
        self.assertEqual(exhibit_audit([a,b],[("image","A",a)]),
                         {"generated":["a.png","b.png"],"selected":["a.png"],"not_selected":["b.png"]})

    def test_duplicate_and_unknown(self):
        a,b=Path("a.png"),Path("b.png")
        for rows in ([("image","A",a)]*2,[("image","B",b)]):
            with self.assertRaises(ValueError):
                exhibit_audit([a],rows)
