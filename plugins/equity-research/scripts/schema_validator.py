"""Offline Draft 2020-12 contracts. Never retrieve remote references."""
import json
import math
from pathlib import Path
from functools import lru_cache

ROOT = Path(__file__).resolve().parents[1] / "schemas"
BASE = "https://equity-research.invalid/schemas/"

@lru_cache(maxsize=1)
def registry():
    from jsonschema import Draft202012Validator
    from referencing import Registry, Resource
    from referencing.jsonschema import DRAFT202012
    schemas = {}
    resources = Registry()
    for path in sorted(ROOT.rglob("*.schema.json")):
        name = path.relative_to(ROOT).as_posix()
        doc = json.loads(path.read_text(encoding="utf-8"))
        doc["$id"] = BASE + name
        Draft202012Validator.check_schema(doc)
        schemas[name] = doc
        resources = resources.with_resource(BASE + name, Resource.from_contents(doc, default_specification=DRAFT202012))
    return schemas, resources

def finite_json(value):
    if isinstance(value,dict):
        return all(isinstance(k,str) and finite_json(v) for k,v in value.items())
    if isinstance(value,list):
        return all(finite_json(v) for v in value)
    if type(value) in (float,int):
        try:
            return math.isfinite(value)
        except OverflowError:
            return False
    return value is None or isinstance(value,(str,bool))

def validate_contract(name, value):
    """Return stable, path-addressed issues, without echoing untrusted values."""
    from jsonschema import Draft202012Validator, FormatChecker
    if not finite_json(value):
        return [{"code":"SCHEMA_NONFINITE_OR_NONJSON","path":"","severity":"error"}]
    schemas, resources = registry()
    validator = Draft202012Validator(schemas[name], registry=resources, format_checker=FormatChecker())
    issues = []
    for error in sorted(validator.iter_errors(value), key=lambda e: (tuple(map(str,e.absolute_path)), str(e.validator))):
        path = "/" + "/".join(str(x).replace("~","~0").replace("/","~1") for x in error.absolute_path) if error.absolute_path else ""
        issues.append({"code":"SCHEMA_" + str(error.validator).upper(), "path":path, "severity":"error"})
    return issues

def research_errors(data):
    if "schema_version" not in data:
        return []  # legacy v1 semantic validation; do not silently migrate signed snapshots
    if type(data["schema_version"]) is not int or data["schema_version"] != 2:
        return ["Unsupported research schema_version"]
    try:
        return [x["code"] + " at " + (x["path"] or "/") for x in validate_contract("research.schema.json",data)]
    except Exception:
        return ["Schema validation unavailable or contract invalid; v2 blocked"]

if __name__ == "__main__":
    registry()
    print("Local schema definitions validated")
