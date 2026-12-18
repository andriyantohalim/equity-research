"""Check runtime requirements against exact staged constraints without loading code."""
import re

def canonical(name):return re.sub(r"[-_.]+","-",name).lower()

def check_members(files):
    reqs=("requirements-reporting.txt","requirements-guardrails.txt")
    if not set(reqs)<=set(files) or any("constraints/runtime-"+v+".txt" not in files for v in ("3.11","3.12")):raise ValueError("Required runtime dependency payload missing")
    required=set()
    for name in reqs:
        for line in files[name].decode().splitlines():
            line=line.strip()
            if not line or line.startswith("#"):continue
            m=re.fullmatch(r"([A-Za-z0-9_.-]+)(?:\[[A-Za-z0-9_,.-]+\])?(?:[<>=!~][A-Za-z0-9.,<>=!~+-]+)",line)
            if not m:raise ValueError("Unsafe runtime requirement")
            required.add(canonical(m[1]))
    for version in ("3.11","3.12"):
        seen=set()
        for line in files["constraints/runtime-"+version+".txt"].decode().splitlines():
            line=line.strip()
            if not line or line.startswith("#"):continue
            m=re.fullmatch(r"([A-Za-z0-9_.-]+)==([A-Za-z0-9.!+]+)",line)
            if not m or canonical(m[1]) in seen:raise ValueError("Invalid runtime pin")
            seen.add(canonical(m[1]))
        if not required<=seen or seen&{"hypothesis","pypdfium2","sortedcontainers","coverage"}:raise ValueError("Runtime dependency lock mismatch")
    if "requirements-testing.txt" in files or any(x.startswith("constraints/ci-") for x in files):raise ValueError("Developer constraints in staged package")
