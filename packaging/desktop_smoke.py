"""Execute generated private package diagnostic and hook subprocesses.
A native runner test, not installed AI host acceptance or online provisioning.
"""
import argparse,json,os,platform,subprocess,tempfile
from pathlib import Path
from desktop_candidate import build,sha

def target():
    os_name={"Darwin":"darwin","Linux":"linux","Windows":"windows"}[platform.system()]
    arch={"x86_64":"amd64","amd64":"amd64","arm64":"arm64","aarch64":"arm64"}[platform.machine().lower()]
    return os_name+"-"+arch
def smoke(archive,binary):
    target_name=target()
    with tempfile.TemporaryDirectory(prefix="desktop qualification ") as t:
        root=Path(t)
        results={}
        for host in ("openai","copilot"):
            out=root/host
            receipt=build(archive,sha(Path(archive).read_bytes()),binary,sha(Path(binary).read_bytes()),target_name,host,out,True)
            package=out/"plugins/equity-research"
            data=root/(host+"-state")
            config=json.loads((package/"mcp.json").read_text(encoding="utf-8"))["mcpServers"]["equity-research"]
            exe=package/config["command"]
            env={k:v for k,v in os.environ.items() if k.upper() in {"SYSTEMROOT","WINDIR","COMSPEC","TEMP","TMP","TMPDIR","LANG","LC_ALL"}}
            env.update(PATH="",PLUGIN_ROOT=str(package),PLUGIN_DATA=str(data))
            requests=[{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"fixture","version":"1"}}},{"jsonrpc":"2.0","method":"notifications/initialized"},{"jsonrpc":"2.0","id":2,"method":"tools/list"},{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"setup_status","arguments":{}}}]
            proc=subprocess.run([str(exe),*config["args"]],input="".join(json.dumps(r)+"\n" for r in requests),text=True,env=env,cwd=package,capture_output=True,timeout=60,check=True)
            responses=[json.loads(line) for line in proc.stdout.splitlines()]
            if [r["id"] for r in responses]!=[1,2,3] or {x["name"] for x in responses[1]["result"]["tools"]}!={"runtime_status","setup_status"}:raise ValueError("diagnostic protocol mismatch")
            payload=json.loads(responses[2]["result"]["content"][0]["text"])
            if payload["status"]!="setup_required" or payload["automatic_install"] is not False or data.exists():raise ValueError("unexpected unapproved installation")
            silent=subprocess.check_output([str(exe),"hook",host],env=env,cwd=package,text=True,timeout=10)
            if json.loads(silent)!={}:raise ValueError("unrelated hook emitted context")
            # Explicitly supplied fixture selection is not a host-generated selection event.
            selected=dict(env,EQUITY_RESEARCH_HOOK_HINTS="1",EQUITY_RESEARCH_SELECTED="1")
            hint=json.loads(subprocess.check_output([str(exe),"hook",host],env=selected,cwd=package,text=True,timeout=10))
            if not hint or data.exists():raise ValueError("selected hook mismatch")
            results[host]={"diagnostics":"pass","hook_subprocess":"pass","hook_configuration_generated":receipt["hooks_registered"],"package_receipt_sha256":sha((out/"candidate-receipt.json").read_bytes())}
        return {"status":"pass","target":target_name,"hosts":results,"scope":"Native subprocess, empty PATH; not a clean OS install, not actual desktop host acceptance"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--archive",required=True);p.add_argument("--binary",required=True);a=p.parse_args()
    print(json.dumps(smoke(a.archive,a.binary),indent=2))
if __name__=="__main__":main()
