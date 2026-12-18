import sys, unittest, math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from academic_models import sloan,zmijewski,dechow
class AcademicTests(unittest.TestCase):
    def test_sloan(self):
        p=dict(assets=100,current_assets=30,cash=10,current_liabilities=20,current_debt=5,income_taxes_payable=2)
        r=dict(p,current_assets=40,depreciation_amortization=5)
        self.assertAlmostEqual(sloan(r,p),.05)
        del r["current_debt"]
        self.assertIsNone(sloan(r,p))
    def test_dechow(self):
        c=dict(rsst_accruals=0,change_receivables=0,change_inventory=0,soft_assets=0,change_cash_sales=0,change_roa=0,issuance=0)
        self.assertAlmostEqual(dechow(c)["f_score"],1/(1+math.exp(7.893))/.0037)
    def test_zmijewski(self):
        r=dict(net_income=10,assets=100,liabilities=50,current_assets=20,current_liabilities=10)
        self.assertAlmostEqual(zmijewski(r)["value"],-1.908)
