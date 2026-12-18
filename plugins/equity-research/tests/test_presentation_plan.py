import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from research import read
from report_model import build_report,RESEARCH_NOTICE
from presentation_plan import plan
class PresentationPlanTests(unittest.TestCase):
    def test_brief_retains_notice_and_sources(self):
        d=read(Path(__file__).resolve().parents[1]/'examples/synthetic.json')
        m=build_report(d);slides=list(plan(d,m,[]))
        self.assertEqual(slides[-1][1],'Disclaimer')
        self.assertIn('Company Overview',[s[1] for s in slides])
        self.assertIn(RESEARCH_NOTICE,next(s[2] for s in slides if s[1]=='Research Conclusion'))
        self.assertLessEqual(len(slides),15)
