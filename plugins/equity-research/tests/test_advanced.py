import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import capital_allocation, economic_profit, valuation_history, growth_quality, factor_analysis, bank_analysis, reit_analysis, monte_carlo


def annual(y, **kw):
    return dict(date=f"{y}-12-31",period_start=f"{y}-01-01",available_on=f"{y+1}-03-01",source_ids=["s"],**kw)


def point(date, **kw):
    return dict(date=date,available_on=date,source_ids=["s"],**kw)


def fixture(key, rows, basis="FY", sector="operating"):
    return {"security":{"ticker":"T","exchange":"X","currency":"USD"},"as_of":"2025-12-31","sources":[{"id":"s"}],"financials":[],"advanced_analysis":{key:{"currency":"USD","sector":sector,"basis":basis,"basis_note":"Synthetic fixture, not live data","available_on":"2025-12-31","source_ids":["s"],"rows":rows}}}


class AdvancedTests(unittest.TestCase):
    def test_capital(self):
        d=fixture("capital_allocation",[annual(2024,cfo=100,capex=30,acquisitions=20,dividends=10,repurchases=15,issuance=5,debt_issued=10,debt_repaid=20,revenue=200,research_expense=12)])
        r=capital_allocation.calculate(d)["rows"][0]
        self.assertEqual((r["fcf"],r["capital_uses"],r["operating_cash_after_uses"],r["net_buybacks"],r["net_debt_raised"]),(70,75,25,10,-10))
        del d["advanced_analysis"]["capital_allocation"]["rows"][0]["acquisitions"]
        self.assertIsNone(capital_allocation.calculate(d)["rows"][0]["capital_uses"])
    def test_profit(self):
        d=fixture("economic_profit",[annual(2023,invested_capital=100),annual(2024,invested_capital=120,operating_income=22,tax_rate=.25,wacc=.10)])
        r=economic_profit.calculate(d)["rows"][-1]
        self.assertAlmostEqual(r["roic"],.15)
        self.assertAlmostEqual(r["economic_profit"],5.5)
        self.assertAlmostEqual(r["roic_wacc_spread"],.05)
        d["advanced_analysis"]["economic_profit"]["rows"][0]["invested_capital"]=-10
        self.assertIsNone(economic_profit.calculate(d)["rows"][-1]["roic"])
    def test_history(self):
        rows=[point(f"2025-0{i}-01",market_cap=i*10,earnings=10) for i in range(1,6)]+[point("2025-12-31",market_cap=30,earnings=10)]
        d=fixture("valuation_history",rows,"TTM")
        r=valuation_history.calculate(d)["summary"]["pe"]
        self.assertEqual(r["prior_count"],5)
        self.assertAlmostEqual(r["percentile"],.5)
        rows[-1]["earnings"]=-1
        self.assertIsNone(valuation_history.calculate(d)["summary"]["pe"]["percentile"])
        rows[-1]["available_on"]="2026-01-01"
        with self.assertRaises(ValueError): valuation_history.calculate(d)
    def test_growth(self):
        d=fixture("growth_quality",[annual(2023,revenue=100,eps=1,operating_income=10,diluted_shares=100),annual(2024,revenue=110,eps=1.2,operating_income=22,diluted_shares=90,organic_growth=.06,fx_effect=.01,ma_effect=.03,other_effect=0)])
        r=growth_quality.calculate(d)["rows"][-1]
        self.assertAlmostEqual(r["revenue_growth"],.1)
        self.assertAlmostEqual(r["margin_change"],.1)
        self.assertAlmostEqual(r["diluted_share_growth"],-.1)
        d["advanced_analysis"]["growth_quality"]["rows"][-1]["organic_growth"]=.2
        with self.assertRaises(ValueError): growth_quality.calculate(d)
    def test_factors(self):
        rows=[point("2025-12-31",ticker="T",exchange="X",roic=.3,volatility=.3)]+[point("2025-12-31",ticker=f"P{i}",exchange="X",roic=i/10,volatility=i/10) for i in range(1,6)]
        d=fixture("factor_analysis",rows,"same_date_cohort")
        r={v["factor"]:v for v in factor_analysis.calculate(d)["rows"]}
        self.assertAlmostEqual(r["roic"]["percentile"],.5)
        self.assertAlmostEqual(r["volatility"]["percentile"],.5)
        self.assertIsNone(r["earnings_yield"]["percentile"])
        rows.pop()
        self.assertIsNone({v["factor"]:v for v in factor_analysis.calculate(d)["rows"]}["roic"]["percentile"])
    def test_bank(self):
        d=fixture("bank",[annual(2024,net_interest_income=30,average_earning_assets=1000,net_income_common=15,average_tangible_common_equity=100,cet1_capital=120,risk_weighted_assets=1000,cet1_required=.10,loans=500,nonperforming_loans=10)],sector="bank")
        r=bank_analysis.calculate(d)["rows"][0]
        self.assertAlmostEqual(r["nim"],.03)
        self.assertAlmostEqual(r["rotce"],.15)
        self.assertAlmostEqual(r["cet1_buffer"],.02)
        self.assertAlmostEqual(r["npl_ratio"],.02)
        d["advanced_analysis"]["bank"]["rows"][0]["nonperforming_loans"]=501
        with self.assertRaises(ValueError): bank_analysis.calculate(d)
    def test_reit(self):
        d=fixture("reit",[annual(2024,net_income=80,real_estate_da=30,property_sale_gain=10,impairment_adjustments=0,ffo_other_adjustments=0,maintenance_capex=10,affo_adjustments=0,reported_affo=90,distributions=72,units=10,market_cap=900,nav_equity=1000)],sector="reit")
        r=reit_analysis.calculate(d)["rows"][0]
        self.assertEqual(r["ffo"],100)
        self.assertEqual(r["reconciled_affo"],90)
        self.assertAlmostEqual(r["affo_payout"],.8)
        self.assertAlmostEqual(r["p_affo"],10)
        d["advanced_analysis"]["reit"]["rows"][0]["reported_affo"]=100
        with self.assertRaises(ValueError): reit_analysis.calculate(d)
    def test_simulation(self):
        row=point("2025-12-31",draws=100,seed=42,wacc_low=.1,wacc_mode=.1,wacc_high=.1,growth_low=.02,growth_mode=.02,growth_high=.02,scale_low=1,scale_mode=1,scale_high=1)
        d=fixture("monte_carlo",[row],"base_fcff_sensitivity")
        d["valuation"]=[{"name":"base","fcff":[10],"wacc":.1,"growth":.02,"cash":0,"debt":0,"shares":10,"source_ids":["s"]}]
        # Constant triangular distributions must equal deterministic DCF.
        r=monte_carlo.calculate(d)
        self.assertEqual(r,monte_carlo.calculate(d))
        self.assertAlmostEqual(r["rows"][0]["conditional_per_share_quantiles"]["50"],12.5)
        row["growth_high"]=.095
        with self.assertRaises(ValueError): monte_carlo.calculate(d)
    def test_missing_and_invalid(self):
        for module in (capital_allocation,economic_profit,valuation_history,growth_quality,factor_analysis,bank_analysis,reit_analysis,monte_carlo):
            self.assertEqual(module.calculate({})["status"],"unavailable")
        d=fixture("capital_allocation",[annual(2024,cfo=True)])
        with self.assertRaises(ValueError): capital_allocation.calculate(d)
        d=fixture("capital_allocation",[annual(2024,cfo=100)])
        d["financials"]=[{"period_type":"annual","period_end":"2024-12-31","cfo":99}]
        with self.assertRaises(ValueError): capital_allocation.calculate(d)
        d=fixture("capital_allocation",[annual(2024,cfo=100)])
        d["security"]["analytics_profile"]="financial"
        with self.assertRaises(ValueError): capital_allocation.calculate(d)

if __name__=="__main__": unittest.main()
