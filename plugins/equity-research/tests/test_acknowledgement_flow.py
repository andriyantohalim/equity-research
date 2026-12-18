import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from acknowledgement_flow import prepare,observe,gate
from capability_gate import configure,ACCEPT
class AcknowledgementFlowTests(unittest.TestCase):
    def setUp(self):
        self.request=configure("advanced_research",["balanced_thesis","scenarios"],"Synthetic PDF")
        self.pending=prepare(self.request,"fixture",2)
        self.reply=dict(conversation_id="fixture",turn=3,role="user",text=ACCEPT)
    def test_exact_subsequent_scope(self):
        ack,record=observe(self.request,self.pending,self.reply)
        self.assertEqual(record["status"],"permitted")
        self.assertEqual(ack["user_reply"],ACCEPT)
        self.assertNotIn("user_reply",record)
        self.assertNotIn("conversation_id",record)
    def test_copilot_selection_and_replay_blocked(self):
        for changes in ({"text":"Acknowledge — include thesis + scenarios (advanced); PDF"},{"text":"Yes"},{"role":"assistant"},{"turn":2},{"conversation_id":"other"}):
            with self.subTest(changes=changes),self.assertRaises(ValueError):observe(self.request,self.pending,{**self.reply,**changes})
        with self.assertRaises(ValueError):observe(dict(self.request,scope="Different format"),self.pending,self.reply)
        with self.assertRaises(ValueError):gate(self.request)
    def test_standard_and_locked(self):
        standard=configure("standard_research",["fundamentals"],"Synthetic PDF")
        self.assertEqual(gate(standard)[1]["status"],"permitted")
        with self.assertRaises(ValueError):configure("advanced_research",["investment_rating"],"Synthetic PDF")
