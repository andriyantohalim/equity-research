import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from performance_benchmark import measure,usage
from research import read

class PerformanceTests(unittest.TestCase):
    def test_measurement_shape(self):
        d=read(ROOT/"examples/synthetic.json")
        ticks=iter(range(20))
        r=measure(d,2,clock=lambda:next(ticks))
        self.assertTrue(r["synthetic"])
        self.assertEqual(r["phases"]["report_model"]["median_seconds"],1)
        self.assertIsNone(r["host_usage"]["tokens"])
        with self.assertRaises(ValueError):measure(d,0)
    def test_explicit_cost_only(self):
        r={"model":"fixture","input_tokens":1000000,"output_tokens":500000}
        self.assertIsNone(usage(r)["estimated_cost"])
        r["rates"]={"currency":"USD","input_per_million":"2","output_per_million":"4"}
        self.assertEqual(float(usage(r)["estimated_cost"]["amount"]),4)
        for bad in (True,-1,1.5):
            with self.assertRaises(ValueError):usage(dict(r,input_tokens=bad))
        r["rates"]["input_per_million"]="NaN"
        with self.assertRaises(ValueError):usage(r)
