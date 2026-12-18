import copy,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from cross_host_regression import assess,HOSTS
from research import read
from guardrail_engine import digest

class CrossHostTests(unittest.TestCase):
    def test_missing_and_mismatched_evidence_block(self):
        self.assertEqual(assess({h:{} for h in HOSTS},"a"*40,"b"*64)["status"],"blocked")
        with self.assertRaises(ValueError):assess({},"a"*40,"b"*64)
    def test_recorded_candidate_not_acceptance(self):
        snapshot=digest(read(ROOT/"examples/synthetic_full.json"))
        vectors=read(ROOT/"evals/golden-full-vectors.json")
        records={}
        for h in HOSTS:
            binding=dict(host=h,revision="a"*40,archive_sha256="b"*64)
            records[h]={**binding,"runtime":{**binding,"status":"recorded_candidate"},
                        "numeric":{"status":"pass","snapshot_sha256":snapshot,"vectors_sha256":digest(vectors),
                           "observations":[{"engine":v["engine"],"row":v["row"],"values":copy.deepcopy(v["expected"])} for v in vectors["vectors"]]},
                        "reports":{"status":"structural_pass","snapshot_sha256":snapshot,"formats":["pdf","docx","xlsx","pptx","html"],"rating":"NO_RATING"},
                        "resilience":{"status":"pass","synthetic":True,"rating":"NO_RATING"}}
        result=assess(records,"a"*40,"b"*64)
        self.assertEqual(result["status"],"recorded_regression_candidate")
        self.assertFalse(result["publication_approval"])
        self.assertEqual(result["host_acceptance"],"not_established")
        records["copilot"]["numeric"]["observations"][0]["values"]["fcf"]=999
        self.assertEqual(assess(records,"a"*40,"b"*64)["status"],"blocked")
