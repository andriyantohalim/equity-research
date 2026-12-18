"""Real SDK streamable HTTP application over an ASGI test connection (not a live TLS socket)."""
import base64,hashlib,json,sys,time,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))

class HTTPMCPTests(unittest.TestCase):
    def test_authenticated_protocol_and_signed_report(self):
        from starlette.testclient import TestClient
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        from remote_auth import Registry,Partition,IdentityScope
        from remote_transport import build_http
        from remote_limits import Limits
        from signed_delivery import Signer,SignedApplication,verify_signature
        fixture=json.loads((ROOT/"examples/synthetic.json").read_text(encoding="utf-8"))
        registry=Registry({k:hashlib.sha256(k.encode()*43).hexdigest() for k in ("a","b")})
        signer=Signer(Ed25519PrivateKey.generate())
        partition=Partition(registry,factory=lambda owner:SignedApplication(owner,signer))
        self.addCleanup(partition.close)
        app=IdentityScope(Limits(build_http(partition,host="mcp.example.test",authorize=registry.authenticate)),registry)
        with TestClient(app,base_url="https://mcp.example.test") as client:
            seq=[0]
            def request(method,params,owner="a",extra=None):
                seq[0]+=1
                headers={"Authorization":"Bearer "+owner*43,"Accept":"application/json, text/event-stream","MCP-Protocol-Version":"2025-03-26"}
                headers.update(extra or {})
                return client.post("/mcp",headers=headers,json={"jsonrpc":"2.0","id":seq[0],"method":method,"params":params})
            def rpc(method,params,owner="a"):
                r=request(method,params,owner)
                self.assertEqual(r.status_code,200,r.text[:1000])
                value=r.json();self.assertIn("result",value,value)
                return value["result"]
            def call(name,owner="a",**args):
                result=rpc("tools/call",{"name":name,"arguments":args},owner)
                self.assertFalse(result.get("isError",False),result)
                return result.get("structuredContent") or json.loads(result["content"][0]["text"])
            self.assertEqual(request("tools/list",{},owner="c").status_code,401)
            self.assertEqual(request("tools/list",{},extra={"Origin":"https://evil.example"}).status_code,403)
            for who in ("a","b"):
                rpc("initialize",{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"fixture","version":"1"}},who)
            self.assertIn("generate_report",{t["name"] for t in rpc("tools/list",{})["tools"]})
            self.assertEqual(call("runtime_status")["capabilities"]["transport"],"streamable_http")
            key=call("create_research_session")["session"]
            self.assertEqual(call("get_research_session",owner="b",session=key)["status"],"blocked")
            self.assertEqual(call("ingest_research_data",session=key,snapshot=fixture)["status"],"completed")
            analysis=call("run_research_pipeline",session=key,commands=["fundamentals"])
            self.assertEqual(analysis["status"],"completed",analysis)
            self.assertEqual(call("get_analysis_result",session=key,analysis_id=analysis["analysis_id"],command="fundamentals")["result"]["data"][0]["fcf"],130)
            review=call("review_research",session=key,format="pdf",features=["fundamentals"])
            self.assertEqual(review["status"],"completed",review)
            report=call("generate_report",session=key,review_id=review["review_id"])
            self.assertEqual(report["delivery_state"],"verified_engine_artifact",report)
            rid=report["report_id"]
            receipt=verify_signature(report["signed_receipt"],signer.public,now=int(time.time()))
            self.assertEqual(receipt["principal"],"a")
            self.assertEqual(receipt["artifact_sha256"],report["artifact_sha256"])
            self.assertEqual(call("verify_report",session=key,report_id=rid)["status"],"hashes_match")
            self.assertEqual(call("get_report",owner="b",session=key,report_id=rid)["status"],"blocked")
            data=bytearray();offset=0
            while offset is not None:
                chunk=call("get_report",session=key,report_id=rid,offset=offset)
                data.extend(base64.b64decode(chunk["data"],validate=True))
                offset=chunk["next_offset"]
                self.assertLessEqual(len(data),report["bytes"])
            self.assertEqual(hashlib.sha256(data).hexdigest(),receipt["artifact_sha256"])
            self.assertTrue(data.startswith(b"%PDF"))
