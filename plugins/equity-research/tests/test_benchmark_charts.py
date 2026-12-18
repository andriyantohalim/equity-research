import sys,unittest,datetime
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from benchmark_charts import aligned,validate
class BenchmarkChartsTests(unittest.TestCase):
    def fixture(self):
        days=[(datetime.date(2026,1,1)+datetime.timedelta(days=i)).isoformat() for i in range(21)]
        return {"as_of":"2026-02-01","security":{"currency":"USD"},"price_basis":"raw","sources":[{"id":"p"},{"id":"b"}],
                "prices":[{"date":t,"close":100+i,"source_id":"p"} for i,t in enumerate(days)],
                "benchmark_prices":[{"benchmark_id":"Index","date":t,"close":50+i,"currency":"USD","price_basis":"raw","source_ids":["b"]} for i,t in enumerate(days)]}
    def test_common_dates_and_rebase(self):
        d=self.fixture();d["benchmark_prices"].pop(5)
        dates,values,ids=aligned(d)
        self.assertEqual(len(dates),20)
        self.assertEqual(values["Subject"][0],100)
        self.assertEqual(values["Benchmark: Index"][-1],140)
        self.assertEqual(ids,["b","p"])
        d["benchmark_prices"].pop(4)
        self.assertIsNone(aligned(d))
    def test_mixed_basis_blocked(self):
        d=self.fixture();d["benchmark_prices"][0]["price_basis"]="split_adjusted"
        self.assertTrue(validate(d))
