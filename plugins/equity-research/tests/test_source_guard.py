import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from research import read
from guardrail_engine import load_policy, digest
from source_guard import evidence_template, source_guard

class SourceGuardTests(unittest.TestCase):
    def setUp(self):
        self.d=read(Path(__file__).resolve().parents[1]/"examples/synthetic.json")
        self.p=load_policy()
        self.e=evidence_template(self.d)
        self.e["sources"]["fixture"].update(kind="regulatory",content_sha256="a"*64)
        for row in self.e["items"].values():
            row.update(status="supported",supports=[{"source_id":"fixture","locator":"table 1","excerpt":"fixture only","excerpt_sha256":digest("fixture only")}])
    def test_structural_receipts_and_mutation(self):
        self.assertEqual(source_guard(self.d,{"source_evidence":self.e},self.p),[])
        self.d["financials"][0]["revenue"]+=1
        self.assertTrue(source_guard(self.d,{"source_evidence":self.e},self.p))
    def test_conflict_and_missing(self):
        self.assertTrue(source_guard(self.d,{},self.p))
        self.e["items"]["/prices"]["conflicts"]=["different close"]
        self.assertTrue(source_guard(self.d,{"source_evidence":self.e},self.p))
