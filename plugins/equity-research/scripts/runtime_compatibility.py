"""Canonical supported interpreter versions; platform qualification is separate."""
import json
from runtime_profile import SUPPORTED
PYTHON_VERSIONS=tuple(".".join(map(str,v)) for v in SUPPORTED)
PORTABILITY_RUNNERS=("ubuntu-latest","windows-latest")
def matrix():
    return {"include":[{"os":os,"python":version} for os in PORTABILITY_RUNNERS for version in PYTHON_VERSIONS]}
if __name__=="__main__":print(json.dumps(matrix(),separators=(",",":")))
