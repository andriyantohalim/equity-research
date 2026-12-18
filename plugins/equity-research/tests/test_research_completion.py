import copy,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from research import read
from research_completion import assess

class CompletionTests(unittest.TestCase):
    def setUp(self):self.d=read(Path(__file__).resolve().parents[1]/'examples/synthetic.json')
    def test_missing_is_not_unavailable_and_input_is_immutable(self):
        before=copy.deepcopy(self.d);r=assess(self.d)
        self.assertEqual(before,self.d)
        self.assertEqual(r['rating'],'NO_RATING')
        self.assertEqual(r['suggested_report'],'brief')
        self.assertEqual(next(x for x in r['sections'] if x['section']=='sentiment')['status'],'not_attempted')
    def test_failed_access_distinct_from_partial_data(self):
        self.d['prices']=[]
        self.d['data_availability']={'datasets':{'prices':{'status':'provider_error','reason':'Transport failed','attempts':[{'provider':'authorized','outcome':'provider_error'}]}}}
        row=next(x for x in assess(self.d)['sections'] if x['section']=='technical')
        self.assertEqual(row['status'],'access_failed')
        self.assertEqual(row['attempts'][0]['outcome'],'provider_error')
    def test_invalid_input_blocked(self):
        self.d['prices'][0]['source_id']='unknown'
        with self.assertRaises(ValueError):assess(self.d)
    def test_optional_metrics_do_not_become_missing_mandatory_sections(self):
        r=assess(self.d)
        self.assertNotIn('bank',[x['section'] for x in r['sections']])
        self.assertNotIn('monte_carlo',[x['section'] for x in r['sections']])

    def test_three_level_readiness_and_empty_snapshot(self):
        self.assertEqual(assess(self.d)['readiness'],'limited_brief')
        d=copy.deepcopy(self.d)
        d.update(financials=[],prices=[],sections=[],valuation=[])
        r=assess(d)
        self.assertEqual(r['readiness'],'insufficient_evidence')
        self.assertEqual(r['suggested_report'],'brief')
        self.assertEqual(r['delivery_action'],'explain_blocker_and_required_data')
        self.assertEqual(r['rating'],'NO_RATING')
        self.assertEqual(r['snapshot_fingerprint'],assess(d)['snapshot_fingerprint'])
