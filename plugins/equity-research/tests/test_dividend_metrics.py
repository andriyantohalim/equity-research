import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
from dividend_metrics import calculate, validate_inputs, ddm_value


def fixture():
    d={"as_of":"2025-12-31","security":{"currency":"USD"},"sources":[{"id":"s"}],
       "price_basis":"raw","prices":[{"date":"2025-12-31","close":20,"source_id":"s"}]}
    meta={"source_ids":["s"],"available_on":"2025-12-31"}
    d["dividend_analysis"]={**meta,"currency":"USD","share_basis":"split_adjusted_to_as_of",
        "sector_basis":"operating_company","coverage_status":"complete","coverage_start":"2022-01-01",
        "coverage_end":"2025-12-31","basis_note":"Synthetic fixture",
        "events":[{**meta,"ex_date":f"{year}-06-01","kind":"regular","dps":v} for year,v in [(2022,1),(2023,1.1),(2024,1.2),(2025,1.5)]]
          +[{**meta,"ex_date":"2025-06-01","kind":"special","dps":.5}],
        "forward":{**meta,"annual_regular_dps":1.6,"method":"announced_annual","basis_note":"Synthetic"},
        "current_shares":{**meta,"date":"2025-12-31","shares":100},
        "capital":[{**meta,"period_type":"ttm","period_start":"2025-01-01","period_end":"2025-12-31","basis_note":"Synthetic",
                    "common_dividends_paid":150,"common_net_income":200,"cfo":300,"capex":100,"repurchases":80,"issuance":20}],
        "stress":[{**meta,"name":"bear","fcf":-20,"common_dividends":150,"basis_note":"Synthetic assumption"}],
        "ddm":{**meta,"method":"gordon","next_dps":1.6,"cost_of_equity":.10,"terminal_growth":.02,"basis_note":"Synthetic assumption"}}
    return d


class DividendTests(unittest.TestCase):
    def test_metrics(self):
        d=fixture()
        self.assertEqual(validate_inputs(d),[])
        r=calculate(d)
        self.assertAlmostEqual(r["ttm_regular_yield"],.075)
        self.assertAlmostEqual(r["ttm_total_yield"],.10)
        self.assertAlmostEqual(r["indicated_forward_yield"],.08)
        self.assertAlmostEqual(r["growth_cagr"]["3"],1.5**(1/3)-1)
        self.assertEqual(r["increase_streak_years"],3)
        self.assertEqual(r["payment_streak_years"],4)
        self.assertAlmostEqual(r["capital"][0]["fcf_payout"],.75)
        self.assertAlmostEqual(r["capital"][0]["shareholder_yield"],.105)
        self.assertIsNone(r["stress"][0]["fcf_payout"])
        self.assertEqual(r["stress"][0]["cash_shortfall"],170)
        self.assertAlmostEqual(r["ddm"]["fair_value_per_share"],20)
    def test_missing_and_partial_not_zero(self):
        d=fixture()
        d["dividend_analysis"]["coverage_status"]="partial"
        self.assertIsNone(calculate(d)["ttm_regular_dps"])
        del d["dividend_analysis"]
        self.assertEqual(calculate(d)["status"],"unavailable")
    def test_confirmed_nonpayer(self):
        d=fixture()
        x=d["dividend_analysis"]
        x["events"]=[]
        del x["ddm"],x["forward"]
        self.assertEqual(calculate(d)["ttm_regular_dps"],0)
        self.assertIsNone(calculate(d)["growth_cagr"]["1"])
    def test_price_basis_and_stale(self):
        d=fixture()
        d["price_basis"]="total_return_adjusted"
        self.assertIsNone(calculate(d)["ttm_total_yield"])
        d["price_basis"]="raw"
        d["prices"][0]["date"]="2025-12-01"
        self.assertIsNone(calculate(d)["ttm_regular_yield"])
    def test_rejects_bad_inputs(self):
        for mutate in (lambda x:x["events"].append(copy.deepcopy(x["events"][0])),
                       lambda x:x["events"][0].update(available_on="2026-01-01"),
                       lambda x:x["events"][0].update(source_ids=["unknown"]),
                       lambda x:x["ddm"].update(terminal_growth=.1),
                       lambda x:x.update(currency="SGD"),
                       lambda x:x["events"][0].update(dps=-1)):
            d=fixture()
            mutate(d["dividend_analysis"])
            self.assertTrue(validate_inputs(d))
            with self.assertRaises(ValueError):
                calculate(d)
    def test_sector_and_ddm(self):
        d=fixture()
        x=d["dividend_analysis"]
        x["sector_basis"]="reit"
        x["stress"]=[]
        x["capital"][0]["distributable_income"]=180
        r=calculate(d)
        self.assertIsNone(r["capital"][0]["fcf_payout"])
        self.assertAlmostEqual(r["capital"][0]["distributable_income_payout"],150/180)
        self.assertAlmostEqual(ddm_value({"method":"multi_stage","forecast_dps":[1,1],"cost_of_equity":.1,"terminal_growth":0}),10)
        self.assertIsNone(ddm_value(x["ddm"],.02,.02))

    def test_missing_events_not_confirmed_zero(self):
        d=fixture()
        del d["dividend_analysis"]["events"]
        self.assertTrue(validate_inputs(d))

    def test_source_receipts_exact(self):
        from source_guard import targets
        d=fixture()
        items=targets(d)
        for path,(value,ids) in items.items():
            if path.startswith("/dividend_analysis/"):
                node=d
                for key in path.split("/")[1:]:
                    node=node[int(key)] if isinstance(node,list) else node[key]
                self.assertEqual(value,node)
                self.assertEqual(ids,["s"])
        self.assertIn("/dividend_analysis/ddm",items)
        self.assertIn("/dividend_analysis/coverage_status",items)

    def test_canonical_report_and_cli(self):
        from research import read, validate, main
        from report_model import build_report
        from tempfile import TemporaryDirectory
        d=read(Path(__file__).resolve().parents[1]/"examples"/"synthetic.json")
        # Reuse only synthetic inputs, dates, and evidence identifier from the fixture.
        meta={"source_ids":[d["sources"][0]["id"]],"available_on":d["as_of"]}
        x={"currency":d["security"]["currency"],"share_basis":"split_adjusted_to_as_of",
           "sector_basis":"operating_company","coverage_status":"partial",
           "coverage_start":d["as_of"],"coverage_end":d["as_of"],"basis_note":"Synthetic incomplete coverage",
           "events":[],**meta}
        d["dividend_analysis"]=x
        self.assertFalse(validate(d)["errors"])
        report=build_report(d)
        self.assertEqual(report["rating"],"NO_RATING")
        self.assertEqual(report["dividend_analysis"]["status"],"partial")
        self.assertTrue(any(s["title"]=="Dividend Analysis" for s in report["sections"]))
        from research import write
        with TemporaryDirectory() as tmp:
            path=Path(tmp)
            write(path/"input.json",d)
            self.assertEqual(main(["dividends","--input",str(path/"input.json"),"--out",str(path/"result.json")]),0)
            self.assertTrue((path/"result.json").is_file())
