"""Canonical offline CI/local qualification commands and expected outcomes."""
import hashlib
import json
P="plugins/equity-research/"
S=P+"scripts/"
F=P+"examples/synthetic.json"
def checks(version):
    def c(id,args,expected=0,timeout=300):return {"id":id,"command":args,"expected_exit":expected,"timeout_seconds":timeout}
    py=["@python"]
    def script(id,name,*args,expected=0,timeout=300):return c(id,py+[name,*args],expected,timeout)
    return [
      script("structure","scripts/validate.py"),
      script("static_runtime","scripts/static_runtime_checks.py"),
      c("lint",py+["-m","ruff","check","."]),
      c("pip_check",py+["-m","pip","check"]),
      script("dependency_lock",S+"dependency_lock.py","--constraints",P+"constraints/ci-"+version+".txt"),
      c("dependency_inventory",py+["-m","pip","freeze","--all"]),
      script("dependency_evidence","scripts/dependency_evidence.py","--constraints",P+"constraints/runtime-"+version+".txt","--out","@work/dependency-evidence.json"),
      script("package_reproduction","scripts/reproduce_package.py","--out","@work/package"),
      script("schemas",S+"schema_validator.py"),
      c("plugin_tests",py+["-m","coverage","run","-m","unittest","discover","-s",P+"tests","-v"],timeout=1200),
      c("coverage_combine",py+["-m","coverage","combine","--keep","@work"]),
      c("coverage_json",py+["-m","coverage","json","-o","@work/coverage.json"]),
      script("coverage_gate",S+"coverage_gate.py","--coverage","@work/coverage.json","--out","@work/coverage-gate.json"),
      script("coverage_gaps",S+"coverage_gaps.py","--coverage","@work/coverage.json","--out","@work/coverage-gaps.json"),
      c("host_delivery_regression",py+["-m","unittest","discover","-s",P+"tests","-p","test_host_delivery_acceptance.py","-v"],timeout=600),
      c("repository_tests",py+["-m","unittest","discover","-s","tests","-v"],timeout=600),
      script("skill_traceability",S+"skill_traceability.py"),
      script("mutation_checks",S+"mutation_check.py",timeout=600),
      script("synthetic_run",S+"research.py","run","--input",F,"--out","@work/research-output"),
      script("golden",S+"golden_qualification.py","--out","@work/golden-full.json"),
      script("resilience",S+"synthetic_resilience.py","--out","@work/resilience.json"),
      script("onboarding",S+"onboarding.py","--host","codex","--goal","lookup"),
      script("diagnostics",S+"installation_diagnostics.py"),
      script("runtime",S+"runtime_profile.py","doctor","--require","dev"),
      script("render",S+"research.py","report","--input",F,"--out","@work/reports","--formats","docx,xlsx,pptx,pdf,html",timeout=600),
      script("reopen",S+"verify_reports.py","--directory","@work/reports"),
      script("report_reproduction",S+"report_reproducibility.py","--out","@work/report-reproducibility.json",timeout=1200),
      script("sample_library",S+"generate_sample_reports.py","--out","@work/samples",timeout=600),
      script("sample_check","scripts/qualification_assertions.py","samples","@work/samples/sample-index.json"),
      script("plan",S+"workflow.py","plan","--snapshot",F,"--out","@work/ledger.json"),
      script("deny_publication",S+"workflow.py","check","--snapshot",F,"--ledger","@work/ledger.json","--out","@work/decision.json",expected=2),
      script("decision_check","scripts/qualification_assertions.py","decision","@work/decision.json"),
      script("restricted_report",S+"research.py","report","--input",F,"--out","@work/restricted","--formats","html"),
      script("restricted_check","scripts/qualification_assertions.py","report","@work/restricted/research-audit.json"),
      script("performance",S+"performance_benchmark.py","--input",F,"--iterations","3","--out","@work/performance.json"),
      script("performance_budget","scripts/performance_budget.py","--input","@work/performance.json","--out","@work/performance-budget.json"),
    ]

def fingerprint(version):
    return hashlib.sha256(json.dumps(checks(version),sort_keys=True,separators=(",",":")).encode()).hexdigest()

def complete(record):
    version=".".join(str(record.get("python","")).split(".")[:2])
    if version not in ("3.11","3.12") or record.get("version")!=2 or record.get("manifest_sha256")!=fingerprint(version):return False
    rows=record.get("checks")
    expected=checks(version)
    if not isinstance(rows,list) or len(rows)!=len(expected):return False
    return all(isinstance(row,dict) and row.get("id")==spec["id"] and row.get("command")==spec["command"]
               and type(row.get("exit_code")) is int and row["exit_code"]==spec["expected_exit"]
               and row.get("status")=="pass" and row.get("skipped") is False for row,spec in zip(rows,expected))
