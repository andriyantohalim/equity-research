"""Run curated mutations in temporary package copies; never modify the checkout."""
import argparse,json,shutil,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
MUTANTS=(("fcf_sign","research.py",'fcf = sub(g("cfo"),g("capex"))','fcf = sub(g("cfo"),-g("capex") if g("capex") is not None else None)',"test_reference_calculations.py"),
         ("provider_authorization","data_provider.py","if all(entry[key] for key in flags) and dataset in datasets","if any(entry[key] for key in flags) and dataset in datasets","test_data_provider.py"))

def run(root=ROOT):
    rows=[]
    with tempfile.TemporaryDirectory(prefix="equity-mutation-") as tmp:
        base=Path(tmp)/"package"
        shutil.copytree(root,base,ignore=shutil.ignore_patterns("__pycache__",".venv","output",".git"))
        def tests(pattern):
            return subprocess.run([sys.executable,"-m","unittest","discover","-s","tests","-p",pattern],cwd=base,capture_output=True,text=True,timeout=120)
        for ident,file,old,new,pattern in MUTANTS:
            path=base/"scripts"/file; original=path.read_text()
            if original.count(old)!=1:raise ValueError("Mutation anchor changed: "+ident)
            baseline=tests(pattern)
            if baseline.returncode:raise ValueError("Baseline test failure: "+ident)
            try:
                path.write_text(original.replace(old,new))
                shutil.rmtree(base/"scripts"/"__pycache__",ignore_errors=True)
                result=tests(pattern)
                status="killed" if result.returncode==1 and "FAIL:" in result.stderr and "ERROR:" not in result.stderr else "survived" if result.returncode==0 else "invalid"
                rows.append({"id":ident,"status":status})
            finally:
                path.write_text(original);shutil.rmtree(base/"scripts"/"__pycache__",ignore_errors=True)
    return {"status":"pass" if all(r["status"]=="killed" for r in rows) else "blocked","mutants":rows,"score":100*sum(r["status"]=="killed" for r in rows)/len(rows),"scope":"Curated mutations only, not whole-module mutation coverage."}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.parse_args()
    result=run();print(json.dumps(result,indent=2))
    return 0 if result["status"]=="pass" else 2
if __name__=="__main__":raise SystemExit(main())
