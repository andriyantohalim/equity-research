from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from acquisition_fallback import acquire,ProviderUnavailable
from research import read
import providers

def denied():
    raise ProviderUnavailable("access_denied","Blocked")

class FallbackTests(unittest.TestCase):
    def test_fallback_and_denied(self):
        data,state=acquire([("first",denied),("second",lambda:{"value":1})])
        self.assertEqual(data,{"value":1})
        self.assertEqual([a["outcome"] for a in state["attempts"]],["access_denied","success"])
        data,state=acquire([("first",denied)])
        self.assertIsNone(data)
        self.assertEqual(state["status"],"access_denied")

    def test_integrity_failure_not_hidden(self):
        def invalid():
            raise ValueError("Wrong issuer")
        with self.assertRaises(ValueError):
            acquire([("first",invalid),("second",lambda:1)])

    def test_cli_partial_after_identity(self):
        listing={"data":{"fields":["cik","name","ticker","exchange"],"data":[[123,"Synthetic","SYN","Nasdaq"]]},"url":"https://www.sec.gov/files/company_tickers_exchange.json","retrieved_at":"2026-01-01T00:00:00Z"}
        with tempfile.TemporaryDirectory() as t, patch.object(providers,"sec_json",side_effect=[listing,ProviderUnavailable("access_denied","Blocked")]):
            out=Path(t)/"research.json"
            self.assertEqual(providers.main.__module__,"providers")
            with patch.object(sys,"argv",["providers","--ticker","SYN","--as-of","2025-12-31","--out",str(out)]):
                self.assertEqual(providers.main(),0)
            d=read(out)
            self.assertEqual(d["financials"],[])
            self.assertEqual(d["data_availability"]["datasets"]["financials"]["status"],"access_denied")
            self.assertEqual(read(str(out)+".validation.json")["status"],"partial")
