"""Real pinned Python SDK client against the native diagnostic server (no installed host)."""
import argparse,asyncio,json,os,tempfile
from pathlib import Path
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters,stdio_client

async def probe(binary,package):
    with tempfile.TemporaryDirectory() as root:
        state=Path(root)/"unconfigured"
        env={k:v for k,v in os.environ.items() if k.upper() in {"SYSTEMROOT","WINDIR","TEMP","TMP","TMPDIR"}}
        env.update(PLUGIN_ROOT=str(Path(package).resolve()),PLUGIN_DATA=str(state),PATH="")
        params=StdioServerParameters(command=str(Path(binary).resolve()),args=["serve"],env=env)
        async with stdio_client(params) as (read,write):
            async with ClientSession(read,write) as client:
                await client.initialize()
                tools=await client.list_tools()
                if {x.name for x in tools.tools}!={"runtime_status","setup_status"}:raise ValueError("unexpected native tool inventory")
                result=await client.call_tool("setup_status",{})
                row=json.loads(result.content[0].text)
                if row["status"]!="setup_required" or row["automatic_install"] is not False or state.exists():raise ValueError("unexpected provisioning")
    return {"status":"pass","scope":"real SDK native diagnostic subprocess, not desktop acceptance"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--binary",required=True);p.add_argument("--package",required=True);a=p.parse_args()
    print(json.dumps(asyncio.run(asyncio.wait_for(probe(a.binary,a.package),timeout=60))))
if __name__=="__main__":main()
