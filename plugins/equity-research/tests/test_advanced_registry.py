import sys
import json
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from advanced_analysis import FEATURES, calculate, validate_inputs, evidence_targets, report_lines
from test_advanced import fixture, annual


class RegistryTests(unittest.TestCase):
    def test_offline_smoke(self):
        d=fixture("capital_allocation",[annual(2024,cfo=100,capex=30)])
        out=calculate(d)
        self.assertEqual(len(out),8)
        self.assertEqual(out["capital_allocation"]["rows"][0]["fcf"],70)
        self.assertTrue(all(out[k]["status"]=="unavailable" for k in FEATURES if k!="capital_allocation"))
        self.assertNotIn("rating",out)
        self.assertIn("70",str(report_lines("capital_allocation",out["capital_allocation"])))
        json.dumps(out,allow_nan=False)
    def test_source_targets(self):
        d=fixture("capital_allocation",[annual(2024,cfo=100,capex=30)])
        for pointer,value,ids in evidence_targets(d):
            node=d
            for key in pointer.split("/")[1:]:
                node=node[int(key)] if isinstance(node,list) else node[key]
            self.assertEqual(value,node)
            self.assertEqual(ids,["s"])
    def test_unknown_feature_and_bad_data(self):
        self.assertTrue(validate_inputs({"advanced_analysis":{"fake":{}}}))
        d=fixture("capital_allocation",[annual(2024,cfo=True)])
        self.assertTrue(validate_inputs(d))
    def test_empty_legacy(self):
        self.assertEqual(validate_inputs({}),[])
        self.assertTrue(all(r["status"]=="unavailable" for r in calculate({}).values()))

    def test_conflicting_sectors_block(self):
        d=fixture("capital_allocation",[annual(2024,cfo=100)])
        d["advanced_analysis"].update(fixture("bank",[annual(2024)],sector="bank")["advanced_analysis"])
        self.assertTrue(validate_inputs(d))
