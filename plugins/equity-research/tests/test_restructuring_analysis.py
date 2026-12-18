import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from restructuring_analysis import calculate
from test_corporate_events import fixture
from test_transaction_analysis import add


class RestructuringTests(unittest.TestCase):
    def test_layoff(self):
        e=add(fixture()["events"][0],employees_affected=2000,annual_cost_per_employee=120000,annual_offset_costs=40000000,one_time_cash_cost=150000000,first_year_realization_fraction=.5)
        e["kind"]="layoffs"
        r=calculate(e)
        self.assertEqual(r["net_annual_workforce_savings"]["value"],200000000)
        self.assertEqual(r["first_year_net_benefit"]["value"],-50000000)
        self.assertEqual(r["simple_payback_years"]["value"],.75)
        del e["observations"]["annual_cost_per_employee"]
        self.assertIsNone(calculate(e)["simple_payback_years"])
    def test_no_payback_or_cancelled(self):
        e=add(fixture()["events"][0],employees_affected=1,annual_cost_per_employee=10,annual_offset_costs=10,one_time_cash_cost=1)
        e["kind"]="closure"
        self.assertIsNone(calculate(e)["simple_payback_years"])
        e["status"]="rumor"
        self.assertEqual(calculate(e),{})
