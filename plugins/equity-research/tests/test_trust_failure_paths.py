import json,os,subprocess,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch,Mock
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from acknowledgement_flow import prepare,gate,observe
from capability_gate import configure,ACCEPT
from review_guard import payload,review_guard,public_key,KEY_ENV
from guardrail_engine import load_policy,canonical
from execution_receipt import run_research,verify
from types import SimpleNamespace
import test_thesis
class TrustFailurePaths(unittest.TestCase):
    def test_notice_and_reply_boundaries(self):
        request=configure("advanced_research",["balanced_thesis"],"Synthetic PDF")
        for conversation,turn in (("",2),("x"*257,2),("test",True),("test",-1)):
            with self.assertRaises(ValueError):prepare(request,conversation,turn)
        with self.assertRaises(ValueError):prepare(configure("standard_research",["fundamentals"],"Synthetic PDF"),"test",2)
        pending=prepare(request,"test",2)
        reply={"conversation_id":"test","turn":3,"role":"user","text":ACCEPT}
        for bad in (dict(pending,notice="changed"),dict(pending,request_sha256="0"*64),dict(pending,extra=True)):
            with self.assertRaises(ValueError):observe(request,bad,reply)
        for bad in (dict(reply,turn=True),dict(reply,extra=True),dict(reply,text=ACCEPT+" ")):
            with self.assertRaises(ValueError):observe(request,pending,bad)
        with self.assertRaises(ValueError):gate(configure("standard_research",["fundamentals"],"Synthetic PDF"),pending,reply)
    def test_review_timestamp_and_identity(self):
        d=test_thesis.ThesisTests().fixture();d["synthetic"]=True
        d["investment_thesis"]["review"]={"mode":"independent","status":"PASS"}
        ledger={"execution":{"researcher_id":"a","research_run_id":"r","tool_scope":"research_read_only"}}
        policy=load_policy()
        a=payload(d,ledger,policy,"b","q","2026-01-06T00:00:00Z")
        for changes in ({"reviewed_at":None},{"reviewed_at":"bad"},{"reviewed_at":"2026-01-06"},{"reviewed_at":"9999-01-01T00:00:00Z"},{"reviewed_at":"2000-01-01T00:00:00Z"},{"reviewer_id":"a"},{"review_run_id":"r"},{"snapshot_sha256":"0"*64}):
            ledger["review_attestation"]={**a,**changes,"signature":"invalid"}
            self.assertTrue(review_guard(d,ledger,policy),changes)
        ledger["review_attestation"]={**a,"signature":"!!!"}
        self.assertTrue(review_guard(d,ledger,policy))
    def test_missing_and_oversized_trust_key(self):
        with patch.dict(os.environ,{KEY_ENV:""}):
            with self.assertRaises(ValueError):public_key()
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"key";path.write_bytes(b"x"*16385)
            with patch.dict(os.environ,{KEY_ENV:str(path)}):
                with self.assertRaises(ValueError):public_key()
    def test_unsigned_proposal_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"snapshot.json";ledger=root/"ledger.json";out=root/"proposal.json"
            d=test_thesis.ThesisTests().fixture();d["synthetic"]=True
            ledger.write_text(json.dumps({"execution":{"researcher_id":"a","research_run_id":"r","tool_scope":"research_read_only"}}))
            args=[sys.executable,str(ROOT/"scripts/review_payload.py"),"--snapshot",str(source),"--ledger",str(ledger),"--reviewer","b","--review-run-id","q","--reviewed-at","2026-01-06T00:00:00Z","--out",str(out)]
            source.write_text(json.dumps(d))
            self.assertEqual(subprocess.run(args,capture_output=True,timeout=30).returncode,2)
            self.assertFalse(out.exists())
            d["investment_thesis"]["review"]={"mode":"independent","status":"PASS"}
            source.write_text(json.dumps(d))
            self.assertEqual(subprocess.run(args,capture_output=True,timeout=30).returncode,0)
            proposal=json.loads(out.read_bytes());self.assertNotIn("signature",proposal)
            self.assertEqual(out.read_bytes(),canonical(proposal))
            self.assertEqual(subprocess.run(args,capture_output=True,timeout=30).returncode,2)
    def test_failed_receipts_are_never_verified(self):
        source=ROOT/"examples/synthetic.json"
        with tempfile.TemporaryDirectory() as tmp:
            for n,execute in enumerate((Mock(side_effect=OSError("failed")),Mock(return_value=SimpleNamespace(returncode=2)))):
                out=Path(tmp)/str(n)
                result=run_research("fundamentals",source,out,probe=lambda **_:{"profile":"full","core_qualified":True},execute=execute)
                self.assertEqual(result["status"],"failed")
                self.assertTrue((out/"execution-receipt.json").is_file())
                with self.assertRaises(ValueError):verify(out,source)
