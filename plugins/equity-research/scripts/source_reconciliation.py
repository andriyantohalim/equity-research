"""Differential comparison of normalized snapshots; independence requires external review."""
import math
from research import validate,METRICS
from guardrail_engine import digest

def compare(reference,candidate,*,relative_tolerance=0.0,absolute_tolerance=0.0):
    for n in (relative_tolerance,absolute_tolerance):
        if type(n) not in (int,float) or not math.isfinite(n) or not 0<=n<=1:raise ValueError("Invalid comparison tolerance")
    if validate(reference)["errors"] or validate(candidate)["errors"]:raise ValueError("Invalid comparison input")
    if any(reference["security"][k]!=candidate["security"][k] for k in ("issuer","ticker","exchange","currency")) or any(reference[k]!=candidate[k] for k in ("as_of","price_basis")) or reference.get("synthetic",False)!=candidate.get("synthetic",False):raise ValueError("Incompatible reference basis")
    diffs=[];checked=0
    def eq(a,b):
        if type(a) in (int,float) and type(b) in (int,float):
            return math.isclose(a,b,rel_tol=relative_tolerance,abs_tol=absolute_tolerance)
        return a==b
    for dataset,keys,fields in (("financials",("period_type","period_end"),(*METRICS,"currency","available_on")),("prices",("date",),("open","high","low","close","volume"))):
        def index(d):return {tuple(r[k] for k in keys):r for r in d[dataset]}
        a,b=index(reference),index(candidate)
        for key in sorted(a.keys()|b.keys()):
            if key not in a or key not in b:
                diffs.append({"dataset":dataset,"key":list(key),"field":"row","reason":"missing_reference" if key not in a else "missing_candidate"});continue
            for field in fields:
                x,y=a[key].get(field),b[key].get(field)
                if x is None and y is None:continue
                checked+=1
                if not eq(x,y):diffs.append({"dataset":dataset,"key":list(key),"field":field,"reason":"value_or_presence_mismatch"})
    return {"status":"mismatch" if diffs else "consistent" if checked else "blocked",
            "reference_sha256":digest(reference),"candidate_sha256":digest(candidate),
            "fields_compared":checked,"differences":diffs,"independent_review":"not_established",
            "scope":"Matching observations are not proof that either source is accurate or independent."}
