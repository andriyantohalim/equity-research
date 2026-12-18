import ast,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class DefectRegistryTests(unittest.TestCase):
    def test_registered_regressions_resolve(self):
        d=json.loads((ROOT/"evals/defect-regressions.json").read_text())
        self.assertEqual(d["version"],1)
        self.assertEqual(len({x["id"] for x in d["entries"]}),len(d["entries"]))
        for row in d["entries"]:
            self.assertEqual(Path(row["test"]).name,row["test"])
            tree=ast.parse((ROOT/"tests"/row["test"]).read_text())
            self.assertTrue(any(isinstance(x,ast.FunctionDef) and x.name==row["method"] for x in ast.walk(tree)),row)
