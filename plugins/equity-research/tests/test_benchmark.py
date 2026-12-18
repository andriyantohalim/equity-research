import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from benchmark import read,SUITE,template,score

class BenchmarkTests(unittest.TestCase):
    def test_unreviewed_never_passes(self):
        suite=read(SUITE)
        r=template(suite,"a"*40,"2026-01-01")
        result=score(suite,r)
        self.assertEqual(len(result["cases"]),20)
        self.assertEqual(result["status"],"blocked")
    def test_duplicate_rejected(self):
        suite=read(SUITE)
        r=template(suite,"a"*40,"2026-01-01")
        r["results"].append(r["results"][0])
        with self.assertRaises(ValueError): score(suite,r)

    def test_recommendation_never_passes_public_benchmark(self):
        suite=read(SUITE)
        run=template(suite,"a"*40,"2026-01-01")
        for row in run["results"]:
            row.update(snapshot_sha256="b"*64,reviewer="Fixture",review_mode="human",rating="NO_RATING")
            for c in row["checks"]:
                c.update(status="pass",evidence="Synthetic review")
        self.assertEqual(score(suite,run)["status"],"pass")
        run["results"][0]["rating"]="BUY"
        self.assertEqual(score(suite,run)["status"],"blocked")
