"""Run actual bundled offline engines against independent frozen numeric vectors."""
import argparse
import json
import math
import tempfile
from pathlib import Path
from runtime_profile import ROOT
from runtime_qualification import invoke
from guardrail_engine import digest
from research import read

ENGINES=("fundamentals","technical","valuation")

def compare(outputs,vectors):
    if vectors.get("synthetic") is not True or not vectors.get("vectors"):
        raise ValueError("Missing synthetic reference vectors")
    failures=[]
    count=0
    for vector in vectors["vectors"]:
        engine,index=vector["engine"],vector["row"]
        if engine not in ENGINES or type(index) is not int or index<0 or not vector["expected"]:
            raise ValueError("Invalid vector")
        row=outputs[engine][index]
        for key,expected in vector["expected"].items():
            count+=1
            actual=row.get(key)
            equal=key in row and (actual is None if expected is None else type(actual) in (int,float)
                  and math.isclose(actual,expected,rel_tol=1e-10,abs_tol=1e-10))
            if not equal:failures.append({"engine":engine,"row":index,"metric":key})
    return {"status":"pass" if not failures else "fail","values_checked":count,"failures":failures}

def qualify():
    fixture=ROOT/"examples/synthetic_full.json"
    snapshot=read(fixture)
    vectors=read(ROOT/"evals/golden-full-vectors.json")
    if snapshot.get("synthetic") is not True:raise ValueError("Non-synthetic input")
    with tempfile.TemporaryDirectory(prefix="equity-golden-") as tmp:
        work=Path(tmp);outputs={}
        for engine in ENGINES:
            target=work/(engine+".json")
            proc=invoke("research.py",[engine,"--input",fixture,"--out",target],work)
            if proc.returncode!=0:raise ValueError("Bundled engine failed")
            data=read(target)
            if data.get("synthetic") is not True or data["validation"]["errors"]:
                raise ValueError("Invalid engine output")
            outputs[engine]=data["data"]
        result=compare(outputs,vectors)
        observations=[{"engine":v["engine"],"row":v["row"],"values":{k:outputs[v["engine"]][v["row"]][k] for k in v["expected"]}} for v in vectors["vectors"]]
        return {**result,"observations":observations,"snapshot_sha256":digest(snapshot),"vectors_sha256":digest(vectors),
                "output_sha256":{k:digest(v) for k,v in outputs.items()},
                "scope":"Offline synthetic numeric regression; not source certification or host acceptance."}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--out",required=True);a=p.parse_args()
    try:
        result=qualify()
        with Path(a.out).open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
        return 0 if result["status"]=="pass" else 2
    except (OSError,ValueError,KeyError,TypeError,IndexError):return 2
if __name__=="__main__":raise SystemExit(main())
