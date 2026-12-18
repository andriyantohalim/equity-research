import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from sector_valuation import equity_dcf,dividends,residual_income,affo,nav,sotp

class SectorValuationTests(unittest.TestCase):
    def test_equity_dcf_and_ddm(self):
        self.assertAlmostEqual(equity_dcf([10]*5,.1,0,10)["per_share"],10)
        self.assertAlmostEqual(dividends([10]*5,.1,0,10)["per_share"],10)
    def test_residual_income(self):
        self.assertAlmostEqual(residual_income(100,[{"net_income_common":10,"dividends_common":10}],.1,0,10)["per_share"],10)
    def test_asset_methods(self):
        self.assertEqual(affo(100,12,100)["per_share"],12)
        self.assertEqual(nav([100,200],100,20,10)["per_share"],18)
        self.assertEqual(sotp([{"name":"a","enterprise_value":100},{"name":"b","enterprise_value":200}],20,100,10,10,10)["per_share"],20)
    def test_bad_assumptions(self):
        with self.assertRaises(ValueError): dividends([-1],.1,0,1)
        with self.assertRaises(ValueError): equity_dcf([1],.1,.1,1)
        with self.assertRaises(ValueError): affo(-1,12,1)
        with self.assertRaises(ValueError): sotp([{"name":"a","enterprise_value":1}]*2,0,0,0,0,1)
