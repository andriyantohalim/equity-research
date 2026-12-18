"""Operator-run actual native provisioning and research smoke; never installed-host acceptance."""
import argparse,asyncio,base64,hashlib,json,os,subprocess,sys
from pathlib import Path
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters,stdio_client

def sha(data):return hashlib.sha256(data).hexdigest()
async def research(binary,package,state):
    env={k:v for k,v in os.environ.items() if k.upper() in {"SYSTEMROOT","WINDIR","TEMP","TMP","TMPDIR"}}
    env.update(PLUGIN_ROOT=str(package),PLUGIN_DATA=str(state),PATH="")
    fixture=json.loads((package/"examples/synthetic.json").read_text(encoding="utf-8"))
    if fixture.get("synthetic") is not True:raise ValueError("synthetic fixture required")
    async with stdio_client(StdioServerParameters(command=str(binary),args=["serve"],env=env)) as (read,write):
        async with ClientSession(read,write) as client:
            await client.initialize()
            tools={x.name for x in (await client.list_tools()).tools}
            required={"runtime_status","qualify_runtime","create_research_session","ingest_research_data","run_research_pipeline","get_analysis_result","review_research","generate_report","verify_report","get_report"}
            if not required<=tools:raise ValueError("qualified backend not exposed")
            async def call(name,**args):
                r=await client.call_tool(name,args)
                if getattr(r,"is_error",getattr(r,"isError",False)):raise ValueError("MCP error: "+name)
                row=getattr(r,"structured_content",None) or getattr(r,"structuredContent",None)
                return row if row is not None else json.loads(r.content[0].text)
            q=await call("qualify_runtime")
            if q["status"]!="ready":raise ValueError("runtime qualification failed")
            sid=(await call("create_research_session"))["session"]
            if (await call("ingest_research_data",session=sid,snapshot=fixture))["status"]!="completed":raise ValueError("ingestion failed")
            run=await call("run_research_pipeline",session=sid,commands=["fundamentals"])
            if run["status"]!="completed":raise ValueError("pipeline failed")
            result=await call("get_analysis_result",session=sid,analysis_id=run["analysis_id"],command="fundamentals")
            if result["result"]["data"][0]["fcf"]!=130:raise ValueError("synthetic invariant failed")
            review=await call("review_research",session=sid,format="pdf",features=["fundamentals"])
            if review["status"]!="completed":raise ValueError("review failed")
            report=await call("generate_report",session=sid,review_id=review["review_id"])
            if report["delivery_state"]!="verified_engine_artifact" or not 0<report["bytes"]<=20<<20:raise ValueError("artifact not verified")
            rid=report["report_id"]
            if (await call("verify_report",session=sid,report_id=rid))["status"]!="hashes_match":raise ValueError("verification failed")
            offset=0;data=bytearray()
            while offset is not None:
                chunk=await call("get_report",session=sid,report_id=rid,offset=offset)
                if chunk["status"]!="hashes_match":raise ValueError("invalid artifact chunk")
                part=base64.b64decode(chunk["data"],validate=True)
                if not part:raise ValueError("empty artifact chunk")
                data.extend(part)
                if len(data)>report["bytes"]:raise ValueError("artifact exceeds bound")
                next_offset=chunk["next_offset"]
                if next_offset is not None and next_offset!=len(data):raise ValueError("invalid next offset")
                offset=next_offset
            if len(data)!=report["bytes"] or not data.startswith(b"%PDF") or sha(data)!=report["artifact_sha256"]:raise ValueError("artifact mismatch")
            other=(await call("create_research_session"))["session"]
            if (await call("get_report",session=other,report_id=rid))["status"]!="blocked":raise ValueError("cross-session delivery not blocked")
    return {"status":"native_install_smoke_pass","artifact_sha256":sha(data),"artifact_bytes":len(data),"synthetic_fcf":130,"host_acceptance":"not_established"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("package","state","python","catalog-sha256","lock","lock-sha256","out"):p.add_argument("--"+name,required=True)
    p.add_argument("--run-approved-install",action="store_true");a=p.parse_args()
    if not a.run_approved_install or not sys.stdin.isatty():raise ValueError("explicit operator and interactive terminal required")
    package=Path(a.package).resolve();state=Path(a.state).resolve();out=Path(a.out).resolve()
    if state.exists() or out.exists() or package in state.parents or package in out.parents or state==out or state in out.parents or out in state.parents:raise ValueError("fresh separate state and evidence destination required")
    binary=package/"bin"/("runtime-manager.exe" if os.name=="nt" else "runtime-manager")
    manifest=package/"runtime/runtime.json";catalog=package/"runtime/uv.json"
    args=["--package",str(package),"--state",str(state),"--profile","local-mcp","--manifest",str(manifest),"--python",a.python,"--catalog",str(catalog),"--trusted-catalog-sha256",a.catalog_sha256,"--lock",str(Path(a.lock).resolve()),"--trusted-lock-sha256",a.lock_sha256]
    subprocess.run([str(binary),"guided-plan",*args],check=True,timeout=120)
    # The actual native executable asks the human for action-bound approval.
    subprocess.run([str(binary),"guided-setup",*args],check=True,timeout=2400)
    row=asyncio.run(asyncio.wait_for(research(binary,package,state),timeout=900))
    row.update(runtime_receipt_sha256=sha((state/"active.json").read_bytes()),launcher_sha256=sha(binary.read_bytes()),catalog_sha256=a.catalog_sha256,lock_sha256=a.lock_sha256,python=a.python,scope="actual native runtime + synthetic MCP PDF, not clean OS or installed desktop host")
    with out.open("x",encoding="utf-8") as f:json.dump(row,f,indent=2);f.write("\n")
    print(json.dumps(row,indent=2))
if __name__=="__main__":main()
