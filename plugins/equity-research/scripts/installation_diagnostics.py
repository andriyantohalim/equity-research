"""Offline installation diagnosis with shareable, path-free results."""
import argparse
import json
import re
from pathlib import Path
from runtime_profile import ROOT,doctor

REQUIRED=("plugin.json",".codex-plugin/plugin.json","policies/regulatory-content.json",
          "policies/guardrails.json","references/research-output-boundaries.md",
          "skills/equity-regulatory-guardrails/SKILL.md","skills/equity-research-smoke-test/SKILL.md",
          "requirements-reporting.txt","requirements-guardrails.txt")

def diagnose(root=ROOT,*,probe=doctor,expected_version=None):
    root=Path(root)
    findings=[]
    def issue(code,action):findings.append({"code":code,"action":action})
    missing=[k for k in REQUIRED if not (root/k).is_file()]
    version=None
    if missing:issue("incomplete_package","Reinstall from the authorized matching package; do not bypass missing policy.")
    else:
        try:
            m=json.loads((root/"plugin.json").read_text(encoding="utf-8"))
            c=json.loads((root/".codex-plugin/plugin.json").read_text(encoding="utf-8"))
            candidate=m["version"]
            version=candidate if isinstance(candidate,str) and re.fullmatch(r"[0-9]{1,9}\.[0-9]{1,9}\.[0-9]{1,9}",candidate) else None
            if (m["name"]!="equity-research" or version is None
                    or any(m[k]!=c[k] for k in ("name","version","description"))):
                issue("manifest_mismatch","Use one consistent package version and reinstall.")
            policy=json.loads((root/"policies/regulatory-content.json").read_text(encoding="utf-8"))
            if (policy.get("scope")!="general_research_only" or policy.get("semantic_review_required") is not True
                    or any(policy.get(k) is not False for k in ("allow_investment_recommendations","allow_personalized_advice","allow_trade_execution"))):
                issue("unsafe_policy","Stop affected research and restore the official package.")
            if json.loads((root/"policies/guardrails.json").read_text(encoding="utf-8"))["publication"]["distribution"]!="public_research_only":
                issue("unsafe_policy","Restore the official research-only package.")
        except (ValueError,KeyError,TypeError,OSError,AttributeError):
            issue("invalid_package_metadata","Reinstall a valid package; do not edit policy to bypass checks.")
    if expected_version is not None and expected_version!=version:
        issue("version_mismatch","Refresh the registered marketplace and verify the installed version.")
    runtime=probe(root)
    if not runtime["supported_python"]:issue("unsupported_python","Use Python 3.11 or 3.12.")
    if runtime["profile"]=="skills_only":issue("runtime_incomplete","Use runtime_profile setup with explicit approval or provide limited factual research.")
    fatal={"incomplete_package","manifest_mismatch","unsafe_policy","invalid_package_metadata","version_mismatch"}
    return {"version":1,"package_version":version,"skill_count":len(list((root/"skills").glob("*/SKILL.md"))),
            "missing_members":missing,"python":runtime["python"],"runtime_profile":runtime["profile"],
            "missing_modules":{k:v["missing"] for k,v in runtime["groups"].items()},
            "status":"blocked" if any(x["code"] in fatal for x in findings) else "limited" if findings else "local_checks_pass",
            "findings":findings,"host_invocation":"not_checked","live_data":"not_checked",
            "scope":"Read-only local diagnosis; no environment variables, absolute paths, raw exceptions or host acceptance evidence."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--expected-version")
    a=p.parse_args()
    result=diagnose(expected_version=a.expected_version)
    print(json.dumps(result,indent=2))
    return 2 if result["status"]=="blocked" else 0
if __name__=="__main__":raise SystemExit(main())
