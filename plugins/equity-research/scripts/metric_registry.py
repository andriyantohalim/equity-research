"""Deterministic availability checks for the existing fundamental calculations."""
import json
from pathlib import Path
from math import isfinite
from functools import lru_cache

@lru_cache(maxsize=1)
def metrics():
    return json.loads((Path(__file__).resolve().parents[1]/"schemas/financial-metric-registry.json").read_text())["metrics"]

def missing_inputs(metric,current,prior):
    def finite(x):
        return type(x) in (int,float) and isfinite(x)
    missing=[]
    for key in metrics()[metric]["inputs"]:
        if key.startswith("prior."):
            value=prior.get(key[6:])
        else:
            value=current.get(key)
        if not finite(value):
            missing.append(key)
    return missing
