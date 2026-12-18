import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from providers import quarterly_facts,annual_facts

class InterimFactsTests(unittest.TestCase):
    security={'cik':'0000000123','currency':'USD'}
    def fact(self,value,start='2025-04-01',end='2025-06-30',filed='2025-08-01',acc='0000000123-25-000002',form='10-Q'):
        r=dict(val=value,end=end,filed=filed,accn=acc,form=form)
        if start is not None:r['start']=start
        return r
    def payload(self,**tags):return {'cik':123,'facts':{'us-gaap':{k:{'units':{'USD':v}} for k,v in tags.items()}}}
    def test_ytd_not_misrepresented_as_quarter(self):
        p=self.payload(Revenues=[self.fact(110)],NetCashProvidedByUsedInOperatingActivities=[self.fact(70,start='2025-01-01')])
        rows,sources,provenance,notes=quarterly_facts(p,self.security,'2025-09-01','2025-09-01T00:00:00Z')
        self.assertEqual(rows[0]['revenue'],110);self.assertIsNone(rows[0]['cfo'])
        self.assertEqual(rows[0]['period_type'],'quarter');self.assertEqual(len(sources),1)
        self.assertEqual(provenance[0]['metric_tags']['revenue'],'Revenues')
    def test_instant_fields_and_no_synthetic_total_debt(self):
        p=self.payload(Revenues=[self.fact(110)],RetainedEarningsAccumulatedDeficit=[self.fact(50,start=None)],LongTermDebtNoncurrent=[self.fact(7,start=None)],DepreciationDepletionAndAmortization=[self.fact(4)])
        row=quarterly_facts(p,self.security,'2025-09-01','2025-09-01T00:00:00Z')[0][0]
        self.assertEqual(row['retained_earnings'],50);self.assertEqual(row['long_term_debt'],7)
        self.assertIsNone(row.get('debt'));self.assertIsNone(row['depreciation'])
    def test_cutoff_and_accessions_are_not_spliced(self):
        p=self.payload(Revenues=[self.fact(110)],NetIncomeLoss=[self.fact(12,filed='2025-08-02',acc='0000000123-25-000003')])
        row=quarterly_facts(p,self.security,'2025-08-01','2025-08-01T23:59:59Z')[0][0]
        self.assertEqual(row['revenue'],110);self.assertIsNone(row['net_income'])
        row=quarterly_facts(p,self.security,'2025-09-01','2025-09-01T00:00:00Z')[0][0]
        self.assertEqual(row['net_income'],12);self.assertIsNone(row['revenue'])
    def test_annual_flows_not_imported_as_quarter_or_q4_inferred(self):
        p=self.payload(Revenues=[self.fact(400,start='2025-01-01',end='2025-12-31',filed='2026-02-01',form='10-K')])
        self.assertEqual(quarterly_facts(p,self.security,'2026-03-01','2026-03-01T00:00:00Z')[0],[])
        self.assertEqual(annual_facts(p,self.security,'2026-03-01','2026-03-01T00:00:00Z')[0][0]['revenue'],400)
    def test_invalid_counts_and_negative_balance_component(self):
        p=self.payload(Revenues=[self.fact(110)],LongTermDebtNoncurrent=[self.fact(-7,start=None)])
        row=quarterly_facts(p,self.security,'2025-09-01','2025-09-01T00:00:00Z')[0][0]
        self.assertIsNone(row['long_term_debt'])
        for count in (0,-1,21,True):
            with self.subTest(count=count),self.assertRaises(ValueError):
                quarterly_facts(p,self.security,'2025-09-01','2025-09-01T00:00:00Z',count)
