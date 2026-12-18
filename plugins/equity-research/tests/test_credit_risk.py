import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from credit_risk import merton,liquidity_stress
class CreditTests(unittest.TestCase):
    def test_distance(self):
        self.assertAlmostEqual(merton(100,.2,100,.02,1)["risk_neutral_model_probability"],.5)
        with self.assertRaises(ValueError): merton(100,0,100,.02,1)
    def test_stress(self):
        self.assertEqual(liquidity_stress(10,5,12,4,-2)["surplus_or_shortfall"],-3)
