"""Check complete, current requirement-to-evaluation mapping; not proof of execution."""
import json
from pathlib import Path
from evaluate import suite,ROOT

def check(matrix,value,root=ROOT):
    expected={}
    for c in value["cases"]:
        expected.setdefault(c["skill"],{}) .update({c["id"]+"/"+v["id"]:(v["description"],v["critical"],c["id"]) for v in c["criteria"]})
    rows=matrix["skills"]
    if matrix.get("version")!=1 or len(rows)!=len(expected) or {r["skill"] for r in rows}!=set(expected):
        raise ValueError("Skill mapping mismatch")
    gaps=[]
    for row in rows:
        skill=row["skill"]; req=row["requirements"]
        observed={x["id"]:(x["description"],x["critical"],x["case"]) for x in req}
        if len(req)!=len(observed) or observed!=expected[skill]:raise ValueError("Stale requirement mapping")
        for path in row["related_python_tests"]:
            if Path(path).name!=path or not path.startswith("test_") or not (root/"tests"/path).is_file():raise ValueError("Unknown related test")
        if not row["related_python_tests"]:gaps.append(skill)
    return {"skills":len(rows),"requirements":sum(len(v) for v in expected.values()),"python_mapping_review_required":gaps,"status":"mapped_not_executed"}

def main():
    print(json.dumps(check(json.loads((ROOT/"evals/skill-traceability.json").read_text()),suite()),indent=2))
if __name__=="__main__":main()
