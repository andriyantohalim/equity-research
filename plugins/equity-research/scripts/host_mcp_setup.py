"""Generate a configuration candidate, never install, launch or modify a host."""
import argparse,json
from pathlib import Path
from installed_identity import identify
from runtime_profile import ROOT

def local(root,python,host="codex"):
    root=Path(root).expanduser()
    interpreter=Path(python).expanduser()
    if not root.is_absolute() or not interpreter.is_absolute() or not interpreter.is_file():
        raise ValueError("Verified absolute installed package and interpreter paths required")
    root=root.resolve(strict=True)
    identity=identify(root)
    script=root/"scripts/equity_mcp_server.py"
    if not script.is_file() or script.is_symlink():raise ValueError("MCP entrypoint missing")
    if host not in ("codex","copilot"):raise ValueError("Unsupported local host")
    # JSON strings are valid TOML basic strings for these paths; do not run via shell.
    config="[mcp_servers.equity-research]\ncommand = "+json.dumps(str(interpreter),ensure_ascii=False)+"\nargs = ["+json.dumps(str(script),ensure_ascii=False)+"]\n"
    if host=="copilot":
        config=json.dumps({"mcpServers":{"equity-research":{"type":"local","command":str(interpreter),"args":[str(script)],"tools":["*"]}}},indent=2)
    return {"status":"configuration_candidate","host":host,"plugin_version":identity["version"],
            "package_sha256":identity["content_sha256"],"configuration":config,
            "host_acceptance":"not_established","automatic_install":False}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--root",default=str(ROOT));p.add_argument("--python",required=True);p.add_argument("--host",default="codex")
    a=p.parse_args()
    try:print(json.dumps(local(a.root,a.python,a.host),indent=2));return 0
    except (OSError,ValueError,TypeError,KeyError):return 2
if __name__=="__main__":raise SystemExit(main())
