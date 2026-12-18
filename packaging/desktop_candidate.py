"""Generate private, platform-specific candidate from the reviewed public staging ZIP.
Never install, register, publish, fetch, or execute a binary.
"""
import argparse,hashlib,json,re,stat,zipfile
from pathlib import Path,PurePosixPath

TARGETS={"linux-amd64","linux-arm64","darwin-amd64","darwin-arm64","windows-amd64","windows-arm64"}
ROOT=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def verified(path,digest,limit):
    path=Path(path)
    if path.is_symlink() or not path.is_file() or path.stat().st_size>limit:raise ValueError("invalid input")
    data=path.read_bytes()
    if not re.fullmatch(r"[a-f0-9]{64}",digest) or sha(data)!=digest:raise ValueError("reviewed digest mismatch")
    return data
def write_json(path,row):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(row,indent=2)+"\n",encoding="utf-8")
def hook_config(host,target):
    if host=="copilot":
        command={"type":"command","timeoutSec":5}
        if target.startswith("windows-"):command["powershell"]='& (Join-Path $env:PLUGIN_ROOT "bin/runtime-manager.exe") hook copilot'
        else:command["bash"]='"$PLUGIN_ROOT/bin/runtime-manager" hook copilot'
        return ("com.github.copilot/hooks/hooks.json",{"version":1,"hooks":{"sessionStart":[command]}})
    if host!="openai":raise ValueError("unsupported host")
    # Windows shell syntax varies by installed OpenAI surface; no guessed registration.
    if target.startswith("windows-"):return None
    return ("hooks/hooks.json",{"hooks":{"SessionStart":[{"hooks":[{"type":"command","command":"\"$PLUGIN_ROOT/bin/runtime-manager\" hook openai","statusMessage":"Checking Equity Research setup","timeout":5}]}]}})
def build(archive,archive_sha,binary,binary_sha,target,host,out,hooks=False):
    if target not in TARGETS or host not in ("openai","copilot"):raise ValueError("unsupported target or host")
    source=verified(archive,archive_sha,100<<20)
    exe=verified(binary,binary_sha,64<<20)
    out=Path(out).resolve()
    if out.exists():raise ValueError("new output directory required")
    import io
    members={}
    with zipfile.ZipFile(io.BytesIO(source)) as z:
        if len(z.infolist())>5000:raise ValueError("oversized inventory")
        total=0
        for i in z.infolist():
            n=PurePosixPath(i.filename)
            if i.is_dir() or n.is_absolute() or len(n.parts)<2 or n.parts[0]!="equity-research" or any(x in ("",".","..") for x in i.filename.split("/")) or "\\" in i.filename or ":" in i.filename or stat.S_ISLNK(i.external_attr>>16):
                raise ValueError("unsafe archive path")
            rel="/".join(n.parts[1:])
            if not re.fullmatch(r"[A-Za-z0-9_.\-/]+",rel) or rel.startswith(("hooks/","bin/","runtime/","com.github.copilot/hooks/")) or rel in ("mcp.json",".mcp.json","hooks.json"):raise ValueError("unexpected private member")
            if any(x.rstrip(". ")!=x or x.split(".")[0].upper() in {"CON","PRN","AUX","NUL",*(f"COM{k}" for k in range(1,10)),*(f"LPT{k}" for k in range(1,10))} for x in n.parts):raise ValueError("nonportable member")
            total+=i.file_size
            if i.file_size>10<<20 or total>100<<20 or rel.casefold() in {k.casefold() for k in members}:raise ValueError("unsafe archive inventory")
            members[rel]=z.read(i)
    manifest=json.loads(members["plugin.json"])
    overlay=json.loads(members[".codex-plugin/plugin.json"])
    if manifest["name"]!="equity-research" or any(manifest[k]!=overlay[k] for k in ("name","version","description")) or overlay.get("onboardingSkill")!="./skills/equity-research-setup/SKILL.md" or "hooks" in overlay or "extensions" in manifest:
        raise ValueError("unexpected source manifest")
    if "skills/equity-research-setup/SKILL.md" not in members:raise ValueError("setup skill absent")
    package=out/"plugins/equity-research"
    package.mkdir(parents=True)
    for rel,data in members.items():
        p=package/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
    name="runtime-manager.exe" if target.startswith("windows-") else "runtime-manager"
    launcher=package/"bin"/name;launcher.parent.mkdir();launcher.write_bytes(exe);launcher.chmod(0o755)
    profile=package/"runtime"/"runtime.json";profile.parent.mkdir()
    profile.write_bytes((ROOT/"runtime-manager/profiles/equity-research.json").read_bytes())
    (profile.parent/"uv.json").write_bytes((ROOT/"runtime-manager/catalog/uv.json").read_bytes())
    write_json(package/"mcp.json",{"$schema":"https://agent-plugins.org/schemas/1.0.0/mcp.schema.json","mcpServers":{"equity-research":{"type":"stdio","command":"./bin/"+name,"args":["serve"],"cwd":"${PLUGIN_ROOT}"}}})
    config=hook_config(host,target) if hooks else None
    if config:write_json(package/config[0],config[1])
    write_json(out/".agents/plugins/marketplace.json",{"name":"equity-research","interface":{"displayName":"Equity Research"},"plugins":[{"name":"equity-research","source":{"source":"local","path":"./plugins/equity-research"},"policy":{"installation":"AVAILABLE","authentication":"ON_INSTALL"},"category":"Productivity"}]})
    if host=="copilot":
        catalog=json.loads((ROOT/".github/plugin/marketplace.json").read_text(encoding="utf-8"))
        if len(catalog["plugins"])!=1 or catalog["plugins"][0]["name"]!="equity-research":raise ValueError("unexpected Copilot catalog")
        catalog["plugins"][0]["version"]=manifest["version"]
        write_json(out/".github/plugin/marketplace.json",catalog)
    receipt={"status":"private_candidate","host":host,"target":target,"version":manifest["version"],"source_sha256":archive_sha,"launcher_sha256":binary_sha,"hooks_requested":hooks,"hooks_registered":bool(config),"host_acceptance":"not_established","members":{p.relative_to(out).as_posix():sha(p.read_bytes()) for p in sorted(out.rglob("*")) if p.is_file()}}
    write_json(out/"candidate-receipt.json",receipt)
    return receipt
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("archive","archive-sha","binary","binary-sha","target","host","out"):p.add_argument("--"+name,required=True)
    p.add_argument("--hooks",action="store_true")
    a=p.parse_args();print(json.dumps(build(a.archive,a.archive_sha,a.binary,a.binary_sha,a.target,a.host,a.out,a.hooks),indent=2))
if __name__=="__main__":main()
