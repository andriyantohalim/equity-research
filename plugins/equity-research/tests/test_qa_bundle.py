import sys,unittest,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from beta_feedback import template
from qa_bundle import feedback,collect
from research import read
from render import reports
class QAWorkflowTests(unittest.TestCase):
    def test_feedback_is_sanitized(self):
        r=template('a'*40,'b'*64)
        r['issues']=[dict(id='BETA-1',host='codex',area='data_quality',severity='high',state='open',issue_number=None,retest_sha256=None)]
        self.assertEqual(feedback(r)['submission'],'not_sent')
        r['issues'][0]['raw_log']='secret'
        with self.assertRaises(ValueError):feedback(r)
    def test_report_receipt_and_tamper(self):
        d=read(Path(__file__).resolve().parents[1]/'examples/synthetic.json')
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);self.assertFalse(reports(d,p,['html'])['errors'])
            receipt=collect(d,p,{'html'})
            self.assertFalse(receipt['independent_review_recorded'])
            (p/'research.html').write_text('tampered')
            with self.assertRaises(ValueError):collect(d,p,{'html'})
