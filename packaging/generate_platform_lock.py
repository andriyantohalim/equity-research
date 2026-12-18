"""Operator-controlled native lock generation. Output is a review candidate, not a trusted lock."""
import argparse, hashlib, json, os, platform, re, subprocess, sys, tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PIN=re.compile(r"([A-Za-z0-9_.-]+)==([A-Za-z0-9.!+_-]+)((?: +--hash=sha256:[a-f0-9]{64})+)")
def sha(data):return hashlib.sha256(data).hexdigest()
def normalize(text):
    """Flatten uv continuation lines; reject all unsupported syntax rather than stripping markers."""
    rows={};pending=""
    for line in text.splitlines():
        line=line.strip()
        if not line or line.startswith("#"):continue
        if line.endswith("\\"):
            pending+=line[:-1].strip()+" ";continue
        line=" ".join((pending+line).split());pending=""
        match=PIN.fullmatch(line)
        if not match:raise ValueError("unrepresentable or unhashed lock line")
        key=re.sub(r"[-_.]+","-",match[1].lower())
        if key in rows:raise ValueError("duplicate lock entry")
        hashes=sorted(set(match[3].split()))
        rows[key]=key+"=="+match[2]+" "+" ".join(hashes)
    if pending or not rows or len(rows)>1000:raise ValueError("invalid lock inventory")
    return ("\n".join(rows[k] for k in sorted(rows))+"\n").encode()
def generate(uv,uv_sha,out,profile,allow_network=False):
    if not allow_network:raise ValueError("explicit online resolution authorization required")
    uv=Path(uv)
    if not uv.is_absolute() or uv.is_symlink() or not uv.is_file() or uv.stat().st_size>128<<20 or sha(uv.read_bytes())!=uv_sha:raise ValueError("reviewed uv executable required")
    if sys.version_info[:2] not in ((3,11),(3,12)):raise ValueError("run using exact supported native Python")
    if profile not in ("research","local-mcp"):raise ValueError("unsupported profile")
    package=ROOT/"plugins/equity-research"
    req=[package/"requirements-reporting.txt",package/"requirements-guardrails.txt"]
    if profile=="local-mcp":req.append(package/"scripts/requirements-mcp.txt")
    constraints=package/f"constraints/runtime-{sys.version_info.major}.{sys.version_info.minor}.txt"
    inputs={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in [*req,constraints]}
    out=Path(out).resolve()
    if out.exists() or out==ROOT or ROOT in out.parents:raise ValueError("fresh external output directory required")
    out.mkdir(mode=0o700)
    with tempfile.TemporaryDirectory(prefix="equity-lock-") as t:
        work=Path(t); raw=work/"raw.txt"
        env={k:v for k,v in os.environ.items() if k.upper() in {"SYSTEMROOT","WINDIR","TMP","TEMP","TMPDIR","LANG","LC_ALL"}}
        env.update(HOME=t,USERPROFILE=t,UV_CACHE_DIR=str(work/"cache"),PYTHONNOUSERSITE="1")
        cmd=[str(uv),"--no-config","pip","compile","--python",sys.executable,"--no-python-downloads","--generate-hashes","--only-binary",":all:","--no-annotate","--no-header","--default-index","https://pypi.org/simple","--constraint",str(constraints),"--output-file",str(raw),*map(str,req)]
        subprocess.run(cmd,env=env,cwd=t,check=True,timeout=900)
        if raw.stat().st_size>2<<20:raise ValueError("lock exceeds bound")
        normalized=normalize(raw.read_text(encoding="utf-8"))
    if inputs!={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in [*req,constraints]} or sha(uv.read_bytes())!=uv_sha:raise ValueError("resolution inputs changed")
    if profile=="local-mcp" and not any(s.startswith(b"mcp==") for s in normalized.splitlines()):raise ValueError("MCP missing")
    (out/"requirements.lock").write_bytes(normalized)
    receipt={"status":"unreviewed_lock_candidate","profile":profile,"python":platform.python_version(),"platform":platform.system(),"machine":platform.machine(),"uv_sha256":uv_sha,"inputs":inputs,"lock_sha256":sha(normalized),"review":"required","host_acceptance":"not_established"}
    (out/"lock-candidate.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")
    return receipt
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--uv",required=True);p.add_argument("--uv-sha256",required=True);p.add_argument("--out",required=True);p.add_argument("--profile",choices=("research","local-mcp"),default="local-mcp");p.add_argument("--allow-network",action="store_true")
    a=p.parse_args();print(json.dumps(generate(a.uv,a.uv_sha256,a.out,a.profile,a.allow_network),indent=2))
if __name__=="__main__":main()
