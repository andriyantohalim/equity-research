import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"scripts"))
from research import read
from dated_evidence import latest_filing,valuation_requirements
class DatedEvidenceTests(unittest.TestCase):
    def test_exclude_future_filing(self):
        d=read(ROOT/"examples/synthetic.json");p=d["financials"][0]["period_end"]
        row=dict(period_end=p,published_on=d["as_of"],kind="annual",source_id=d["sources"][0]["id"],issuer=d["security"]["issuer"],status="observed")
        future=dict(row,published_on="2099-01-01")
        self.assertEqual(latest_filing(d,[row,future],period_end=p,kind="annual")["selected"],row)
        d["prices"]=[];d.pop("market_valuation",None);d.pop("relative_valuation",None)
        self.assertFalse(valuation_requirements(d)["conditional_dcf"]["needs_current_price"])
