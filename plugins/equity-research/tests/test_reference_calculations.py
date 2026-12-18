"""Hand-derived synthetic reference vectors; no production-generated expected values."""
import sys
import unittest
from datetime import date,timedelta
from fractions import Fraction
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research import fundamentals,technical,dcf,read
from altman import calculate as altman
from piotroski import calculate as piotroski
from event_study import fit_market_model,excess_return
from transaction_analysis import calculate as transaction

class ReferenceCalculationTests(unittest.TestCase):
    def test_accounting_reference(self):
        old=dict(period_type="annual",period_end="2023-12-31",revenue=100,
                 equity=50,debt=30,cash=10,diluted_shares=10)
        new=dict(old,period_end="2024-12-31",revenue=125,gross_profit=50,
                 operating_income=25,net_income=15,cfo=24,capex=9,equity=70,
                 debt=40,cash=20,current_assets=45,current_liabilities=30,
                 tax_rate=.2,diluted_shares=11)
        out=fundamentals({"financials":[old,new]})[-1]
        # Invested capital: 70 and 90; after-tax operating profit: 20.
        for key,expected in dict(revenue_growth=.25,gross_margin=.4,operating_margin=.2,
                net_margin=.12,fcf=15,fcf_margin=.12,current_ratio=1.5,
                debt_to_equity=Fraction(4,7),roe=.25,roic_approx=.25,dilution=.1).items():
            self.assertAlmostEqual(out[key],float(expected),places=12,msg=key)
        self.assertIsNone(fundamentals({"financials":[dict(new,revenue=0)]})[0]["gross_margin"])

    def test_constant_perpetuity_dcf(self):
        # 10 perpetuity at 10% gives EV 100 regardless of explicit horizon.
        for n in (1,3,10):
            row=dict(fcff=[10]*n,wacc=.1,growth=0,cash=8,debt=18,shares=9)
            out=dcf(row)
            self.assertAlmostEqual(out["enterprise_value"],100,places=10)
            self.assertAlmostEqual(out["per_share"],10,places=10)
            self.assertIsNone(dcf(row,w=.1,g=.1))

    def test_technical_reference(self):
        def bars(closes):
            return {"prices":[dict(date=(date(2024,1,1)+timedelta(days=i)).isoformat(),
                    close=c,open=c,high=c+1,low=c-1,volume=100,source_id="fixture")
                    for i,c in enumerate(closes)]}
        rows=technical(bars(list(range(100,140))))
        self.assertIsNone(rows[13]["rsi14"])
        self.assertEqual(rows[14]["rsi14"],100)
        self.assertEqual(rows[19]["sma20"],109.5)
        self.assertEqual(rows[11]["ema12"],105.5)
        self.assertAlmostEqual(rows[25]["macd"],7)
        self.assertAlmostEqual(rows[33]["macd_signal"],7)
        self.assertEqual(rows[13]["atr14"],2)
        flat=technical(bars([100]*22))
        self.assertEqual(flat[-1]["rsi14"],50)
        self.assertEqual(flat[-1]["volatility20_annualized"],0)
        self.assertAlmostEqual(technical(bars([100,120,90]))[-1]["drawdown"],-.25)

    def test_accounting_screens(self):
        row=dict(period_start="2024-01-01",period_end="2024-12-31",available_on="2025-03-01",
                 market_equity_date="2024-12-31",source_ids=["fixture"],assets=100,
                 liabilities=50,current_assets=40,current_liabilities=20,
                 retained_earnings=10,ebit=10,market_equity=50,equity=50,revenue=100)
        d={"as_of":"2025-12-31","security":{"currency":"USD"},"sources":[{"id":"fixture"}],
           "synthetic":True,"financial_health":{"sector":"public_manufacturing","currency":"USD",
           "available_on":"2025-03-01","basis_note":"Synthetic annual comparison",
           "annual":[row],"source_ids":["fixture"]}}
        # .24 + .14 + .33 + .60 + 1 = 2.31
        self.assertAlmostEqual(altman(d)["score"],2.31)
        self.assertIsNone(piotroski(d)["score"])
        row["retained_earnings"]=None
        self.assertIsNone(altman(d)["score"])

    def test_event_and_transaction_arithmetic(self):
        bench=[(i-30)/1000 for i in range(60)]
        stock=[.002+1.5*x for x in bench]
        a,b=fit_market_model(stock,bench)
        self.assertAlmostEqual(a,.002)
        self.assertAlmostEqual(b,1.5)
        self.assertIsNone(fit_market_model(stock,[.01]*60))
        own,market,excess=excess_return(100,110,100,104)
        self.assertAlmostEqual(excess,.06)
        observations={k:dict(value=v,source_ids=["fixture"],basis="scenario")
                      for k,v in dict(buyer_net_income=100,target_net_income=20,
                      after_tax_incremental_earnings=-5,buyer_shares=10,new_shares=2).items()}
        out=transaction(dict(kind="acquisition",status="announced",observations=observations))
        self.assertAlmostEqual(out["eps_change"]["value"],-5/12)
        self.assertEqual(out["eps_change"]["basis"],"scenario")

    def test_peer_reference(self):
        from competitive_metrics import calculate
        groups=calculate(read(ROOT/"examples/competitive-synthetic.json"))["groups"]
        group=groups[-1]
        self.assertEqual(group["statistics"]["subject_rank_desc"],2)
        self.assertAlmostEqual(group["statistics"]["median"],.15)
        self.assertAlmostEqual(group["statistics"]["subject_percentile"],2/3)
