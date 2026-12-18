"""Compile tracked Python source and screen explicit unsafe execution constructs."""
import ast
from pathlib import Path
import argparse

ROOT=Path(__file__).resolve().parents[1]
def inspect(source,name):
    tree=ast.parse(source,filename=name)
    compile(tree,name,"exec")
    issues=[]
    for node in ast.walk(tree):
        if not isinstance(node,ast.Call):continue
        if isinstance(node.func,ast.Name) and node.func.id in ("eval","exec"):issues.append((node.lineno,"dynamic_execution"))
        if isinstance(node.func,ast.Attribute) and isinstance(node.func.value,ast.Name):
            if node.func.value.id=="os" and node.func.attr in ("system","popen"):issues.append((node.lineno,"shell_execution"))
            if node.func.value.id=="subprocess" and any(k.arg=="shell" and not (isinstance(k.value,ast.Constant) and k.value.value is False) for k in node.keywords):issues.append((node.lineno,"shell_execution"))
    return issues
def main():
    p=argparse.ArgumentParser(description=__doc__);p.parse_args()
    failures=[]
    for path in sorted((ROOT/"plugins/equity-research/scripts").glob("*.py")):
        try:failures.extend((path.name,line,reason) for line,reason in inspect(path.read_text(encoding="utf-8"),path.name))
        except SyntaxError:failures.append((path.name,0,"syntax"))
    for row in failures:print(*row)
    return 2 if failures else 0
if __name__=="__main__":raise SystemExit(main())
