import copy,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from host_runtime_acceptance import assess
from provider_discovery import discover
from data_provider import PREFERENCES
class RuntimeAcceptanceTests(unittest.TestCase):
    def test_repeated_evidence_and_provider_independence(self):
        row=dict(host="copilot",revision="a"*40,archive_sha256="b"*64,app_version="fixture",reviewer="fixture",evidence="synthetic record",qualification=dict(profile="full",core_qualified=True,execution={"fundamentals":"pass"},fundamentals_sha256="c"*64),discovery=discover(list(PREFERENCES),[],discovery_status="complete"))
        runs=[dict(copy.deepcopy(row),run_id=str(i)) for i in range(3)]
        def check():return assess(runs,revision="a"*40,archive_sha256="b"*64,host="copilot")
        self.assertEqual(check()["status"],"recorded_candidate")
        self.assertEqual(check()["host_acceptance"],"not_established")
        self.assertEqual(check()["provider_observations"][0]["prices"],"not_visible")
        runs[0]["qualification"]["fundamentals_sha256"]="d"*64
        self.assertEqual(check()["status"],"blocked")
        runs[0]["run_id"]=runs[1]["run_id"]
        with self.assertRaises(ValueError):check()
