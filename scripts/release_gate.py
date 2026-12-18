"""Conservative release evidence gate; does not certify external claims."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import zipfile
from package_public import allowed, PREFIX

REQUIRED=("local_regression","live_equity_benchmark","host_acceptance","artifact_visual_inspection",
          "spreadsheet_recalculation","public_archive_acceptance","trusted_review_operational",
          "regulatory_review","data_and_software_licensing","privacy_and_security_review",
          "marketplace_requirements","external_beta","critical_defects_resolved",
          "repository_history_review","dependency_inventory","runtime_portability","direct_skill_regulatory_review",
          "dependency_vulnerability_audit","reproducible_archive","rollback_rehearsal",
          "repeated_skill_reliability","repeated_company_reliability","critical_mutation_review")

def template(revision,archive_sha256):
    from compliance_review import template as compliance_template
    from mcp_release_gate import template as mcp_template
    return {"version":2,"revision":revision,"archive_sha256":archive_sha256,"mcp":mcp_template(revision,archive_sha256),
            "checks":{k:{"status":"unreviewed","reviewer":"","evidence":"","evidence_sha256":None} for k in REQUIRED},
            "coverage":{p:{"overall":None,"critical":None,"critical_branches":None,"evidence_sha256":None} for p in ("3.11","3.12")},
            "compliance":compliance_template(revision,archive_sha256)}

def is_sha(value):
    return isinstance(value,str) and bool(re.fullmatch(r"[0-9a-f]{64}",value))

def regression_complete(regression):
    from qualification_manifest import complete
    return complete(regression)

def verify_archive(receipt,archive):
    members=receipt.get("members")
    if not isinstance(members,dict) or not members:
        raise ValueError("Missing package member digests")
    with zipfile.ZipFile(archive) as z:
        from archive_limits import check_inventory
        check_inventory(z.infolist())
        names=z.namelist()
        expected={"equity-research/"+k for k in members}
        if len(names)!=len(set(names)) or len({n.casefold() for n in names})!=len(names) or set(names)!=expected:
            raise ValueError("Archive member set differs from receipt")
        for info in z.infolist():
            rel=info.filename[len("equity-research/"):]
            if not allowed(PREFIX+rel) or info.file_size>10_000_000 or (info.external_attr>>16)&0o170000 not in (0,0o100000):
                raise ValueError("Unsafe archive member")
            if hashlib.sha256(z.read(info)).hexdigest()!=members[rel]:
                raise ValueError("Archive member hash mismatch")
        from sync_skill_policies import check_members
        from validate_package_paths import check_members as check_paths
        files={rel:z.read("equity-research/"+rel) for rel in members}
        check_members(files)
        check_paths(files)
        from validate_runtime_package import check_members as check_runtime
        check_runtime(files)
        policy=json.loads(z.read("equity-research/policies/guardrails.json"))
        if policy["publication"].get("distribution")!="public_research_only":
            raise ValueError("Archive does not enforce public research-only policy")
        regulatory=json.loads(z.read("equity-research/policies/regulatory-content.json"))
        if regulatory.get("scope")!="general_research_only" or any(regulatory.get(k) is not False for k in ("allow_investment_recommendations","allow_personalized_advice","allow_trade_execution")) or regulatory.get("semantic_review_required") is not True:
            raise ValueError("Unsafe regulatory-content policy")
        for rel in ("scripts/regulatory_guard.py","scripts/request_classifier.py","skills/equity-regulatory-guardrails/SKILL.md"):
            if rel not in members:
                raise ValueError("Regulatory control missing from archive")
        manifest=json.loads(z.read("equity-research/plugin.json"))
        fallback=json.loads(z.read("equity-research/.codex-plugin/plugin.json"))
        if manifest["version"]!=receipt.get("version") or any(manifest[k]!=fallback[k] for k in ("name","version","description")):
            raise ValueError("Archive manifest mismatch")

def assess(record,receipt,regression,benchmark,hosts,archive,*,qualification_runs=None):
    rev=receipt["revision"]
    digest=hashlib.sha256(Path(archive).read_bytes()).hexdigest()
    if not re.fullmatch("[0-9a-f]{40}",rev) or receipt.get("archive_sha256")!=digest or receipt.get("distribution")!="public_research_only" or record.get("revision")!=rev or record.get("archive_sha256")!=digest:
        raise ValueError("Release evidence does not match staged archive")
    verify_archive(receipt,archive)
    if type(record.get("version")) is not int or record["version"]!=2:
        raise ValueError("Release evidence version 2 required; prepare a fresh checklist")
    checks=record["checks"]
    if set(checks)!=set(REQUIRED):
        raise ValueError("Release checklist mismatch")
    blocked=[]
    for name,row in checks.items():
        if row.get("status")!="pass" or not isinstance(row.get("reviewer"),str) or not row["reviewer"].strip() or not isinstance(row.get("evidence"),str) or not row["evidence"].strip() or not is_sha(row.get("evidence_sha256")):
            blocked.append(name)
    for name in ("data_and_software_licensing","privacy_and_security_review"):
        if not is_sha(checks[name].get("document_sha256")):blocked.append(name+" approved document hash")
    coverage=record.get("coverage",{})
    if not isinstance(coverage,dict) or set(coverage)!={"3.11","3.12"}:
        raise ValueError("Both coverage environments required")
    for py,row in coverage.items():
        if not is_sha(row.get("evidence_sha256")) or any(type(row.get(k)) not in (int,float) or not math.isfinite(row[k]) or not floor<=row[k]<=100 for k,floor in (("overall",85),("critical",95),("critical_branches",90))):
            blocked.append("release coverage "+py)
    if qualification_runs is None:
        blocked.append("recomputed qualification evidence required")
    else:
        from release_evidence import collect
        observed=collect(receipt,archive,qualification_runs)
        if observed["status"]!="local_targets_met" or any(coverage[py]!=observed["environments"][py]["coverage"] for py in ("3.11","3.12")):
            blocked.append("recomputed qualification evidence")
    from compliance_review import assess as assess_compliance
    if assess_compliance(record["compliance"],rev,digest)["status"]!="recorded_review_complete":
        blocked.append("external compliance review packet")
    if regression.get("clean_checkout") is not True or not re.fullmatch(r"3\.(11|12)\.\d+(?:[\w.-]*)?",str(regression.get("python",""))):
        blocked.append("local regression environment")
    if not regression_complete(regression):
        blocked.append("local regression check evidence")
    for name,report in (("local_regression",regression),("live_equity_benchmark",benchmark),("host_acceptance",hosts)):
        if report.get("revision")!=rev or report.get("status")!="pass":
            blocked.append(name+" evidence")
    with zipfile.ZipFile(archive) as z:
        suite_value=json.loads(z.read("equity-research/evals/cases.json"))
        real_suite=json.loads(z.read("equity-research/evals/real-equity-cases.json"))
        expected_tickers=[c["ticker"] for c in real_suite["cases"]]
        suite_hash=hashlib.sha256(json.dumps(suite_value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
    actual=benchmark.get("cases")
    if len(expected_tickers)!=20 or len(set(expected_tickers))!=20 or not isinstance(actual,list) or any(not isinstance(c,dict) or c.get("status")!="pass" for c in actual) or [c.get("ticker") for c in actual]!=expected_tickers:
        blocked.append("all 20 benchmark cases")
    try:
        from datetime import date
        if date.fromisoformat(benchmark["as_of"]).isoformat()!=benchmark["as_of"]:raise ValueError("Noncanonical date")
    except (ValueError,TypeError,KeyError):blocked.append("benchmark cutoff")
    host_rows=hosts.get("hosts",{})
    if not isinstance(host_rows,dict) or set(host_rows)!={"chatgpt","codex","copilot"} or any(not isinstance(row,dict) or row.get("status")!="pass" or row.get("issues")!=[] or type(row.get("runs")) is not int or row["runs"]<3 for row in host_rows.values()):
        blocked.append("all three host acceptance results")
    if hosts.get("archive_sha256")!=digest or hosts.get("suite_hash")!=suite_hash or hosts.get("policy_sha256")!=receipt["members"].get("policies/regulatory-content.json"):
        blocked.append("host acceptance archive/suite/policy binding")
    if "scripts/equity_mcp_server.py" in receipt["members"]:
        from mcp_release_gate import assess as assess_mcp
        mcp=assess_mcp(record.get("mcp"),rev,digest)
        if mcp["status"]!="recorded_candidate":
            blocked.extend("MCP: "+item for item in mcp["blockers"])
    return {"revision":rev,"archive_sha256":digest,"status":"ready_for_manual_release_review" if not blocked else "blocked",
            "blocked":blocked,"scope":"Recorded evidence consistency only; hashes and summaries do not authenticate reviewers or establish source truth. Inspect original evidence and archive independently. No submission or legal certification."}

def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    t=sub.add_parser("prepare")
    for k in ("receipt","out"): t.add_argument("--"+k,required=True)
    c=sub.add_parser("check")
    for k in ("record","receipt","regression","benchmark","hosts","archive","out","python311","python312"): c.add_argument("--"+k,required=True)
    a=p.parse_args()
    try:
        receipt=read(a.receipt)
        result=template(receipt["revision"],receipt["archive_sha256"]) if a.command=="prepare" else assess(read(a.record),receipt,read(a.regression),read(a.benchmark),read(a.hosts),a.archive,qualification_runs={"3.11":a.python311,"3.12":a.python312})
        with Path(a.out).open("x",encoding="utf-8") as f: json.dump(result,f,indent=2)
        print(result.get("status","template"))
        return 2 if result.get("status")=="blocked" else 0
    except (ValueError,KeyError,TypeError,AttributeError,OSError,zipfile.BadZipFile):
        print("Release evidence invalid")
        return 2

if __name__=="__main__":
    raise SystemExit(main())
