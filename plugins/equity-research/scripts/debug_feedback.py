"""Generate sanitized issue drafts and regression specs, never submit them."""
from debug_archive import safe_parts,canonical
from debug_defects import CATALOG
from hashlib import sha256

EXPECTATIONS={
 "policy":"Policy check succeeds or affected work is withheld.",
 "installation":"Matching supported runtime and package checks pass or a limitation is explicit.",
 "session_binding":"Missing or modified analytical results cannot verify.",
 "report_binding":"Modified artifacts or changed scope cannot verify.",
 "binding":"Absent execution receipts never become verified evidence.",
 "quality":"Canonical numerical, scope and source conflict checks fail closed; gaps are disclosed.",
 "visual":"Structural PDF faults are detected; human review remains separate.",
 "host_trace":"Missing or failed caller observations never become verified local execution."
}

def drafts(record):
    parts=safe_parts(record)
    config=parts["configuration.json"]
    rows=[]
    for defect in parts["defects.json"]:
        code=defect["code"];stage=defect["stage"]
        area,severity,hypothesis,target=CATALOG[code]
        ident=sha256(canonical({"code":code,"stage":stage,"host":config["host"],"scope":config["scope"]})).hexdigest()[:16]
        rows.append({"id":"QA-"+ident,"title":"["+severity.upper()+"] "+code.replace("_"," "),
                     "body":"Area: "+area+"\nHost category: "+config["host"]+"\nScope: "+config["scope"]+"\nEvidence: "+defect["evidence"]+"\nStage: "+(stage or "not specified")+"\nHypothesis (unconfirmed): "+hypothesis+"\nReproduce with a fictional or sanitized fixture; inspect original evidence privately.\nExpected: "+EXPECTATIONS[target]+"\nNo independent source or host certification.",
                     "regression":{"id":"REG-"+ident,"target":target,"fixture":"synthetic_or_sanitized","expected":EXPECTATIONS[target],"status":"proposed_not_executed"},
                     "submission":"not_sent"})
    return {"version":1,"issues":rows,"submission":"not_sent","approval_required":True,
            "scope":"Draft specifications only; review locally before explicit issue submission."}
