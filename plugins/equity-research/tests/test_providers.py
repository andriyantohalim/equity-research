import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from providers import resolve, annual_facts, csv_prices, sec_json, SEC_TICKERS

class ProviderTests(unittest.TestCase):
    def setUp(self):
        self.sec=resolve({"fields":["cik","name","ticker","exchange"],"data":[[123,"Synthetic","SYN","Nasdaq"]]},"SYN")
        self.time="2026-01-01T00:00:00+00:00"
    def fact(self, val, filed="2025-02-01", acc="0000000123-25-000001", **extra):
        return dict(val=val,end="2024-12-31",start="2024-01-01",filed=filed,accn=acc,form="10-K",**extra)
    def test_point_in_time_and_accession(self):
        payload={"cik":123,"facts":{"us-gaap":{
            "Revenues":{"units":{"USD":[self.fact(100),self.fact(200,"2025-08-01","0000000123-25-000002")]}},
            "NetIncomeLoss":{"units":{"USD":[self.fact(10),self.fact(20,"2025-08-01","0000000123-25-000003")]}}
        }}}
        rows,sources,prov,notes=annual_facts(payload,self.sec,"2025-06-30",self.time)
        self.assertEqual(rows[0]["revenue"],100)
        self.assertEqual(rows[0]["net_income"],10)
        self.assertEqual(rows[0]["available_on"],"2025-02-01")
        self.assertEqual(len(sources),1)
        self.assertEqual(prov[0]["metric_tags"]["revenue"],"Revenues")
        rows,*_=annual_facts(payload,self.sec,"2025-09-01",self.time)
        self.assertIsNone(rows[0]["revenue"]) # never splice accessions
    def test_conflicting_fact(self):
        payload={"cik":123,"facts":{"us-gaap":{"Revenues":{"units":{"USD":[self.fact(100),self.fact(101)]}}}}}
        rows,_,_,notes=annual_facts(payload,self.sec,"2025-06-30",self.time)
        self.assertIsNone(rows[0]["revenue"])
        self.assertTrue(notes)
    def test_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"prices.csv"
            path.write_text("date,open,high,low,close,volume,ticker,currency\n2025-01-02,10,12,9,11,100,SYN,USD\n2025-01-03,11,12,10,11,200,SYN,USD\n")
            prices,source,excluded=csv_prices(path,self.sec,"2025-01-02","https://example.org/data",self.time,"raw")
            self.assertEqual(len(prices),1)
            self.assertEqual(excluded,1)
            self.assertEqual(source["id"],prices[0]["source_id"])
            with self.assertRaises(ValueError):
                csv_prices(path,self.sec,"2025-01-02","https://example.org/data?key=secret",self.time,"raw")
            path.write_text("date,open,high,low,close,volume\n2025-01-02,10,9,8,11,100\n")
            with self.assertRaises(ValueError):
                csv_prices(path,self.sec,"2025-01-02","https://example.org/data",self.time,"raw")
    def test_offline_cache_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                sec_json(SEC_TICKERS,tmp,None,offline=True)
    def test_ambiguous_identity(self):
        with self.assertRaises(ValueError):
            resolve({"fields":["cik","name","ticker","exchange"],"data":[[123,"A","SYN","X"],[124,"B","SYN","Y"]]},"SYN")
