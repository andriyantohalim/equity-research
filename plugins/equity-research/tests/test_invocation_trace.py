import copy,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from invocation_trace import check,PREFLIGHT,STAGE_SKILLS
from guardrail_engine import digest
from research import read
from workflow import stages_for

class InvocationTraceTests(unittest.TestCase):
    def setUp(self):
        self.d=read(ROOT/"examples/synthetic.json")
        self.t={"host":"codex","snapshot_sha256":digest(self.d),"events":[]}
    def event(self,stage,skill):
        self.t["events"].append(dict(id=str(len(self.t["events"])),stage=stage,skill=skill,
                                     status="observed",evidence="test-only invocation record"))
    def test_missing_preflight_and_out_of_order(self):
        self.event("acquisition",STAGE_SKILLS["acquisition"])
        self.assertEqual(check(self.d,self.t)["status"],"blocked")
        self.event("preflight",PREFLIGHT)
        self.event("validation",STAGE_SKILLS["validation"])
        self.assertTrue(any("prerequisites" in x for x in check(self.d,self.t)["issues"]))
    def test_sequence_binding_and_duplicates(self):
        self.event("preflight",PREFLIGHT)
        for stage in stages_for(self.d):
            self.event(stage,STAGE_SKILLS.get(stage,PREFLIGHT))
        self.assertEqual(check(self.d,self.t)["status"],"recorded_sequence_pass")
        changed=copy.deepcopy(self.d);changed["prices"][0]["volume"]+=1
        with self.assertRaises(ValueError):check(changed,self.t)
        self.t["events"].append(self.t["events"][0])
        with self.assertRaises(ValueError):check(self.d,self.t)
