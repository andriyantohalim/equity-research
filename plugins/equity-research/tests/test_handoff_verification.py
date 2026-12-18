import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from handoff_verification import check
from invocation_trace import PREFLIGHT,STAGE_SKILLS
from guardrail_engine import digest
from research import read
from workflow import stages_for
class HandoffTests(unittest.TestCase):
    def test_valid_and_stale_handoff(self):
        d=read(ROOT/"examples/synthetic.json");h=digest(d);outputs={};trace={"host":"codex","snapshot_sha256":h,"events":[dict(id="pre",skill=PREFLIGHT,stage="preflight",status="observed",evidence="fixture")]}
        for stage,deps in stages_for(d).items():
            skill=STAGE_SKILLS[stage]
            row=dict(version=1,skill=skill,snapshot_sha256=h,status="complete_candidate",observations=[{"pointer":"/financials/0/revenue","value":1000}],findings=[],rating="NO_RATING")
            outputs[stage]=row
            trace["events"].append(dict(id=stage,skill=skill,stage=stage,status="observed",evidence="fixture",inputs={k:digest(outputs[k]) for k in deps},output_sha256=digest(row)))
        self.assertEqual(check(d,trace,outputs)["status"],"recorded_handoffs_pass")
        trace["events"][2]["inputs"]={}
        self.assertEqual(check(d,trace,outputs)["status"],"blocked")
