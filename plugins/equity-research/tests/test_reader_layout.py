import copy,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from research import read
from report_model import build_report,FRONT
from reader_layout import blocks,money,highlights,READER_NOTICE
from thesis import DISCLAIMER

class ReaderLayoutTests(unittest.TestCase):
    def setUp(self):self.d=read(Path(__file__).resolve().parents[1]/'examples/synthetic.json')
    def test_deduplication_preserves_sources_kind_and_qualification(self):
        from reader_layout import distinct_claims
        a={'kind':'fact','text':'Reported growth.','source_ids':['a']}
        rows=[a,dict(a,source_ids=['b']),dict(a,kind='opinion'),dict(a,text='Reported growth, excluding FX.')]
        before=copy.deepcopy(rows)
        result=distinct_claims(rows)
        self.assertEqual(len(result),3)
        self.assertEqual(result[0]['source_ids'],['a','b'])
        self.assertEqual(rows,before)
        self.assertEqual(result[1]['kind'],'opinion')
        self.assertEqual(result[2]['text'],'Reported growth, excluding FX.')

    def test_brief_omits_incomplete_analysis_without_mutating_canonical_evidence(self):
        model=build_report(self.d);before=copy.deepcopy(model);snapshot=copy.deepcopy(self.d)
        rows=list(blocks(self.d,model,[]));titles=[r[1] for r in rows]
        self.assertEqual(model['reader_profile'],'brief')
        for title in FRONT[1:4]:self.assertNotIn(title,titles)
        self.assertNotIn('Research Coverage',titles)
        self.assertEqual(next(r[2] for r in rows if r[1]=='Research Conclusion'),[READER_NOTICE])
        self.assertEqual(rows[-1][2],[DISCLAIMER])
        self.assertEqual(before,model);self.assertEqual(snapshot,self.d)
        self.assertIn('Valuation Analysis',[s['title'] for s in model['sections']])
    def test_brief_keeps_material_facts_and_financial_estimates_with_qualifications(self):
        claims=[{'text':'Control weakness disclosed; statements were not restated.','kind':'fact','source_ids':['fixture']},
                {'text':'Cash conversion is a historical estimate, not a forecast.','kind':'estimate','source_ids':['fixture']},
                {'text':'Unverified future margins.','kind':'assumption','source_ids':['fixture']}]
        self.d['sections']=[{'section_id':'financial_health','title':'Health','claims':claims}]
        rows=list(blocks(self.d,build_report(self.d),[Path('cash-conversion.png'),Path('valuation-sensitivity.png')]))
        rendered=next(r[2] for r in rows if r[1]=='Cash Flow and Reporting Controls')
        self.assertEqual([p.source_ids for p in rendered],[('fixture',),('fixture',)])
        self.assertIn(claims[0]['text'],rendered[0]);self.assertIn(claims[1]['text'],rendered[1])
        self.assertEqual([r[2].name for r in rows if r[0]=='image'],['cash-conversion.png'])
    def test_brief_retains_candlestick_but_not_unsupported_valuation(self):
        images=[Path('price-technical.png'),Path('valuation-sensitivity.png')]
        rows=list(blocks(self.d,build_report(self.d),images))
        self.assertIn(('image','Historical Candlestick Chart and Volume',images[0]),rows)
        self.assertNotIn(images[1],[r[2] for r in rows if r[0]=='image'])
        self.assertLess([r[1] for r in rows].index('Market Price History'),
                        [r[1] for r in rows].index('Research Conclusion'))

    def test_partial_research_keeps_factual_exhibits_only(self):
        names=['price-risk.png','price-recent.png','financial-performance.png','cash-conversion.png',
               'valuation-sensitivity.png','competitive-market-share.png','dividend-history.png']
        rows=list(blocks(self.d,build_report(self.d),[Path(n) for n in names]))
        self.assertEqual({r[2].name for r in rows if r[0]=='image'},set(names[:4]))

    def test_brief_without_prices_does_not_claim_price_history(self):
        model=build_report(self.d)
        self.d['prices']=[]
        rows=list(blocks(self.d,model,[Path('price-technical.png')]))
        self.assertNotIn('Market Price History',[r[1] for r in rows])
        self.assertNotIn('Historical Candlestick Chart and Volume',[r[1] for r in rows])

    def test_standard_preserves_supplied_risk_qualifications(self):
        self.d['sections']=[{'section_id':'risk','title':'Risk','claims':[{'text':f'Risk condition {i}.','kind':'opinion','source_ids':['fixture']} for i in range(12)]}]
        brief=list(blocks(self.d,build_report(self.d),[]))
        self.assertEqual(len(next(r[2] for r in brief if r[1]=='Risk Considerations')),12)
        model=build_report(self.d)
        # Exercise the standard presentation branch; callers cannot inject models
        # into the public renderers, which always derive the profile themselves.
        model['reader_profile']='standard'
        rows=list(blocks(self.d,model,[]));text=' '.join(next(r[2] for r in rows if r[1]=='Risk Analysis'))
        self.assertEqual([r[1] for r in rows[:5]],list(FRONT))
        for i in range(12):self.assertIn(f'Risk condition {i}.',text)
        self.assertNotIn('NO_RATING',' '.join(str(r[2]) for r in rows))
    def test_missing_metrics_do_not_create_unavailable_cards(self):
        self.d['financials'][-1]['revenue']=None;self.d['financials'][-1]['cfo']=None
        self.assertEqual(len(highlights(self.d)),1)
    def test_number_format(self):
        self.assertEqual(money(3.49e12),'USD 3.49tn')
        self.assertEqual(money(115.8e9),'USD 115.80bn')
        self.assertEqual(money(None),'Unavailable')

    def test_complete_profile_actual_reader_exports(self):
        import tempfile
        from render import pdf_report,html_report
        from output_guard import verify_export
        self.d=read(Path(__file__).resolve().parents[1]/'examples/report-v3-synthetic.json')
        model=build_report(self.d);self.assertEqual(model['reader_profile'],'standard')
        with tempfile.TemporaryDirectory() as temp:
            for fmt,render in (('pdf',pdf_report),('html',html_report)):
                path=Path(temp)/('report.'+fmt);render(self.d,path,[]);verify_export(path,fmt,model)
