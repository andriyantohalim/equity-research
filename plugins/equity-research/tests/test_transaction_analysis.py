import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from transaction_analysis import calculate
from test_corporate_events import fixture


def add(event, **numbers):
    for k,v in numbers.items():
        event["observations"][k]={"value":v,"basis":"scenario","source_ids":["s"],"available_at":event["available_at"]}
    return event


class TransactionTests(unittest.TestCase):
    def test_acquisition(self):
        e=add(fixture()["events"][0],buyer_revenue=10,target_revenue=2,buyer_ebitda=2,target_ebitda=.4,annual_synergies=.2,recurring_integration_costs=.1,buyer_net_debt=3,incremental_net_debt=2)
        r=calculate(e)
        self.assertEqual(r["pro_forma_revenue"]["value"],12)
        self.assertAlmostEqual(r["pro_forma_net_leverage"]["value"],2)
        self.assertIsNone(r["eps_change"])
        self.assertEqual(r["pro_forma_revenue"]["basis"],"scenario")
    def test_divestiture(self):
        e=add(fixture()["events"][0],sale_proceeds=800,transaction_costs=20,cash_taxes=30,disposed_ebitda=100,stranded_costs=10,recurring_savings=20)
        e["kind"]="divestiture"
        self.assertEqual(calculate(e)["net_sale_proceeds"]["value"],750)
        self.assertEqual(calculate(e)["annual_ebitda_change"]["value"],-90)
        e["status"]="cancelled"
        self.assertEqual(calculate(e),{})
    def test_zero_and_negative(self):
        e=add(fixture()["events"][0],offer_price=3,unaffected_price=0)
        self.assertIsNone(calculate(e)["offer_premium"])
        e["observations"]["offer_price"]["value"]=-1
        with self.assertRaises(ValueError): calculate(e)
