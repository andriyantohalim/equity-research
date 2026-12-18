import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from altman import calculate
from financial_health import validate_inputs


def fixture():
    return {"as_of":"2025-12-31","security":{"currency":"USD"},"sources":[{"id":"fixture"}],
            "synthetic":True,"financial_health":{"sector":"public_manufacturing","currency":"USD","available_on":"2025-12-31",
            "basis_note":"Synthetic comparable annual data","source_ids":["fixture"],"annual":[
            {"period_start":"2024-01-01","period_end":"2024-12-31","available_on":"2025-03-01","source_ids":["fixture"],
             "assets":100,"liabilities":50,"equity":50,"current_assets":40,"current_liabilities":20,
             "retained_earnings":30,"ebit":10,"revenue":100,"market_equity":100,"market_equity_date":"2024-12-31"}]}}


class AltmanTests(unittest.TestCase):
    def test_original(self):
        r=calculate(fixture())
        self.assertAlmostEqual(r["score"],3.19)
        self.assertEqual(r["zone"],"lower_distress_screen")
    def test_nonmanufacturing(self):
        d=fixture()
        d["financial_health"]["sector"]="nonmanufacturing_operating"
        self.assertAlmostEqual(calculate(d)["score"],4.012)
    def test_missing_and_excluded(self):
        d=fixture()
        del d["financial_health"]["annual"][0]["retained_earnings"]
        self.assertIsNone(calculate(d)["score"])
        d["financial_health"]["sector"]="financial"
        self.assertIsNone(calculate(d)["score"])
        self.assertIsNone(calculate({"sources":[]})["score"])
    def test_validation(self):
        for key,value in (("market_equity_date","2025-01-01"),("available_on","2026-01-01"),("assets",True),("source_ids",["missing"])):
            d=fixture()
            d["financial_health"]["annual"][0][key]=value
            self.assertTrue(validate_inputs(d))
            with self.assertRaises(ValueError):
                calculate(d)
