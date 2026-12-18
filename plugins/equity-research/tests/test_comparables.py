import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from comparables import implied_growth

class ComparablesTests(unittest.TestCase):
    def test_flat_implied_growth(self):
        self.assertAlmostEqual(implied_growth(10,5,.1,0,100),0,places=9)
    def test_unbracketed(self):
        self.assertIsNone(implied_growth(10,5,.1,0,1e12))
    def test_invalid_spread(self):
        with self.assertRaises(ValueError): implied_growth(10,5,.1,.1,100)
