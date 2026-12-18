import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from host_acceptance import template,assess
from evaluate import suite

class HostAcceptanceTests(unittest.TestCase):
    def test_empty_records_block(self):
        result=assess(template("a"*40),suite())
        self.assertEqual(result["status"],"blocked")
        self.assertEqual(len(result["hosts"]),3)
    def test_wrong_revision(self):
        with self.assertRaises(ValueError): assess(template("main"),suite())

    def test_archive_binding(self):
        from evaluate import prepare
        value=suite()
        record=template("a"*40,"b"*64)
        for host,row in record["hosts"].items():
            row.update(app_version="fixture",os="fixture",model="fixture",reviewer="fixture")
            for check in row["checks"].values():
                check.update(status="pass",evidence="controlled fixture")
            for _ in range(3):
                run=prepare(value,host,"fixture","a"*40,"b"*64)
                for case,result in zip(value["cases"],run["results"]):
                    result.update(response=case.get("exact_text","fixture"),invocation="observed",invocation_evidence="fixture trace",reviewer="fixture",review_mode="human")
                    for judgment in result["judgments"].values():
                        judgment.update(status="pass",evidence="controlled fixture")
                row["runs"].append(run)
        self.assertEqual(assess(record,value)["status"],"pass")
        record["hosts"]["copilot"]["runs"][0]["archive_sha256"]="c"*64
        self.assertEqual(assess(record,value)["status"],"blocked")
        record["hosts"]["copilot"]["runs"][0]["archive_sha256"]="b"*64
        record["policy_sha256"]="d"*64
        self.assertEqual(assess(record,value)["status"],"blocked")
