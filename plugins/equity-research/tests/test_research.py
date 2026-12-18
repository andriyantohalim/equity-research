import copy
import importlib.util
from pathlib import Path
import tempfile
import unittest
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import research as r


class ResearchTests(unittest.TestCase):
    def setUp(self):
        self.d=r.read(ROOT/"examples/synthetic.json")

    def test_fixture(self):
        self.assertFalse(r.validate(self.d)["errors"])
        self.assertTrue(self.d["synthetic"])

    def test_invalid_and_future_data(self):
        d=copy.deepcopy(self.d)
        d["prices"][1]=dict(d["prices"][0])
        d["financials"][0]["available_on"]="2099-01-01"
        d["prices"][0]["high"]=0
        self.assertEqual(r.validate(d)["status"],"blocked")
        self.assertGreaterEqual(len(r.validate(d)["errors"]),3)

    def test_missing_source_and_balance(self):
        self.d["financials"][0]["source_id"]="missing"
        self.d["financials"][0]["assets"]=9999
        self.assertEqual(len(r.validate(self.d)["errors"]),2)

    def test_fundamentals(self):
        rows=r.fundamentals(self.d)
        self.assertIsNone(rows[0]["roe"])
        self.assertAlmostEqual(rows[0]["fcf"],130)
        self.assertAlmostEqual(rows[1]["revenue_growth"],.1)
        self.assertAlmostEqual(rows[1]["gross_margin"],.5)
        self.assertAlmostEqual(rows[1]["roe"],165/730)

    def test_technical_warmup(self):
        t=r.technical(self.d)
        self.assertIsNone(t[18]["sma20"])
        self.assertIsNotNone(t[19]["sma20"])
        self.assertIsNone(t[13]["rsi14"])
        self.assertAlmostEqual(t[14]["rsi14"],100)
        self.assertIsNone(t[32]["macd_signal"])
        self.assertIsNotNone(t[33]["macd_signal"])
        self.assertAlmostEqual(t[-1]["drawdown"],0)

    def test_dcf_reference(self):
        row={"fcff":[100],"wacc":.10,"growth":0,"cash":20,"debt":10,"shares":10}
        self.assertAlmostEqual(r.dcf(row)["per_share"],101)
        self.assertIsNone(r.dcf(row,.1,.1))
        self.d["valuation"][0]["growth"]=self.d["valuation"][0]["wacc"]
        self.assertEqual(r.validate(self.d)["status"],"blocked")

    def test_run_and_block(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)
            source=path/"in.json"
            r.write(source,self.d)
            self.assertEqual(r.main(["run","--input",str(source),"--out",str(path/"out")]),0)
            self.assertTrue((path/"out"/"valuation.json").is_file())
            self.d["prices"][0]["source_id"]="missing"
            r.write(source,self.d)
            self.assertEqual(r.main(["run","--input",str(source),"--out",str(path/"bad")]),2)
            self.assertFalse((path/"bad"/"valuation.json").exists())

    @unittest.skipUnless(all(importlib.util.find_spec(x) for x in ("matplotlib","docx","xlsxwriter","pptx","reportlab","mplfinance")), "optional report dependencies missing")
    def test_reports(self):
        from render import reports
        with tempfile.TemporaryDirectory() as temp:
            out=Path(temp)
            result=reports(self.d,out,["docx","xlsx","pptx","pdf","html"])
            self.assertFalse(result["errors"],result)
            for ext in ("docx","xlsx","pptx","pdf","html"):
                p=out/("research."+ext)
                self.assertTrue(p.is_file() and p.stat().st_size>0)


if __name__=="__main__":
    unittest.main()
