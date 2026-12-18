"""Actual SDK client/server subprocess test; no host or remote acceptance claim."""
import asyncio,base64,hashlib,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from runtime_profile import doctor

class MCPStdioE2E(unittest.TestCase):
    def test_real_mcp_research_and_pdf(self):
        from mcp import ClientSession
        from mcp.client.stdio import StdioServerParameters,stdio_client
        self.assertIn(doctor()["profile"],("full","dev"),"MCP integration requires the full analytical environment")
        fixture=json.loads((ROOT/"examples/synthetic.json").read_text(encoding="utf-8"))
        async def flow():
            params=StdioServerParameters(command=sys.executable,args=[str(ROOT/"scripts/equity_mcp_server.py")])
            async with stdio_client(params) as (read,write):
                async with ClientSession(read,write) as client:
                    await client.initialize()
                    tools=await client.list_tools()
                    self.assertEqual({t.name for t in tools.tools},{"runtime_status","qualify_runtime","setup_status","create_research_session","get_research_session","ingest_research_data","acquire_supplied_data","run_research_pipeline","get_analysis_result","review_research","generate_report","verify_report","get_report"})
                    async def call(name,**args):
                        result=await client.call_tool(name,args)
                        payload=getattr(result,"structured_content",None)
                        if payload is None:payload=getattr(result,"structuredContent",None)
                        if payload is None:payload=json.loads(result.content[0].text)
                        self.assertFalse(getattr(result,"is_error",getattr(result,"isError",False)),payload)
                        return payload
                    status=await call("runtime_status")
                    self.assertEqual(status["status"],"candidate")
                    qualification=await call("qualify_runtime")
                    self.assertEqual(qualification["status"],"ready",qualification)
                    self.assertEqual(len(qualification["synthetic_sha256"]),64)
                    key=(await call("create_research_session"))["session"]
                    self.assertEqual((await call("get_research_session",session="../"))["status"],"blocked")
                    self.assertEqual((await call("run_research_pipeline",session=key,commands=["fundamentals"]))["status"],"blocked")
                    self.assertEqual((await call("ingest_research_data",session=key,snapshot=fixture))["status"],"completed")
                    self.assertEqual((await call("ingest_research_data",session=key,snapshot=fixture))["status"],"blocked")
                    result=await call("run_research_pipeline",session=key,commands=["fundamentals"])
                    self.assertEqual(result["status"],"completed",result)
                    values=await call("get_analysis_result",session=key,analysis_id=result["analysis_id"],command="fundamentals")
                    self.assertEqual(values["result"]["data"][0]["fcf"],130)
                    self.assertEqual((await call("review_research",session=key,format="pdf",features=["balanced_thesis"]))["status"],"blocked")
                    review=await call("review_research",session=key,format="pdf",features=["fundamentals"])
                    self.assertEqual(review["status"],"completed",review)
                    report=await call("generate_report",session=key,review_id=review["review_id"])
                    self.assertEqual(report["delivery_state"],"verified_engine_artifact",report)
                    rid=report["report_id"]
                    self.assertEqual((await call("verify_report",session=key,report_id=rid))["status"],"hashes_match")
                    offset=0;data=bytearray()
                    while offset is not None:
                        chunk=await call("get_report",session=key,report_id=rid,offset=offset)
                        self.assertEqual(chunk["status"],"hashes_match")
                        data.extend(base64.b64decode(chunk["data"],validate=True))
                        offset=chunk["next_offset"]
                        self.assertLessEqual(len(data),report["bytes"])
                    self.assertEqual(len(data),report["bytes"])
                    self.assertTrue(data.startswith(b"%PDF"))
                    self.assertEqual(hashlib.sha256(data).hexdigest(),report["artifact_sha256"])
                    other=(await call("create_research_session"))["session"]
                    self.assertEqual((await call("get_report",session=other,report_id=rid))["status"],"blocked")
        asyncio.run(asyncio.wait_for(flow(),timeout=900))
