"""Write coverage.py 7.10+ configuration for parent and subprocess measurement."""
from pathlib import Path

def configure(work,source):
    work=Path(work).resolve();source=Path(source).resolve()
    if not source.is_dir():raise ValueError("Coverage source missing")
    path=work/"coverage.ini"
    with path.open("x",encoding="utf-8") as f:
        f.write("[run]\nbranch = True\nparallel = True\npatch = subprocess\nsource =\n    "+str(source)+"\n")
    return path
