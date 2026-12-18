import sys,unittest
from pathlib import Path
from hypothesis import given,settings,strategies as st
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research import fundamentals,dcf
class FinancialMetamorphicTests(unittest.TestCase):
    @settings(max_examples=40,deadline=None)
    @given(st.integers(1,10000),st.integers(0,10000),st.integers(0,10000),st.integers(1,1000))
    def test_scaling_preserves_margin(self,revenue,cfo,capex,scale):
        row=dict(period_type="annual",period_end="2024-12-31",revenue=revenue,cfo=cfo,capex=capex)
        a=fundamentals({"financials":[row]})[0]
        b=fundamentals({"financials":[dict(row,revenue=revenue*scale,cfo=cfo*scale,capex=capex*scale)]})[0]
        self.assertEqual(b["fcf"],a["fcf"]*scale)
        self.assertAlmostEqual(b["fcf_margin"],a["fcf_margin"],places=10)
    @settings(max_examples=40,deadline=None)
    @given(st.integers(1,10000),st.integers(1,1000),st.integers(1,1000))
    def test_dcf_debt_and_rate(self,flow,debt,shares):
        row=dict(fcff=[flow]*3,wacc=.1,growth=.02,cash=0,debt=debt,shares=shares)
        a=dcf(row)
        self.assertLess(dcf(dict(row,debt=debt+10))["per_share"],a["per_share"])
        self.assertLess(dcf(row,w=.12)["enterprise_value"],a["enterprise_value"])
