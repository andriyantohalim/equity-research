import sys,unittest
from pathlib import Path
from unittest.mock import Mock
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from cross_format_delivery import compare
from research import read
from capability_gate import configure
from scoped_report import scope_for
class CrossFormatTests(unittest.TestCase):
    def setUp(self):
        self.source=ROOT/"examples/synthetic.json"
        self.entries=[{"format":fmt,"directory":"unused","request":configure("standard_research",["fundamentals"],scope_for(read(self.source),fmt)),"pending":None,"reply":None} for fmt in ("pdf","docx")]
        self.record={"status":"hashes_match","delivery_state":"verified_engine_artifact","execution_level":"engine_executed","semantic_sha256":"a"*64,"exhibits_sha256":"b"*64,"exhibit_pixels":["c"*64],"artifact_sha256":"d"*64,"receipt_sha256":"e"*64}
    def test_verified_same_scope(self):
        verifier=Mock(return_value=self.record)
        result=compare(self.source,self.entries,verify=verifier)
        self.assertEqual(result["formats"],["docx","pdf"])
        self.assertEqual(result["host_acceptance"],"not_established")
        self.assertEqual(verifier.call_count,2)
        with self.assertRaises(ValueError):compare(self.source,self.entries,require_all=True,verify=verifier)
    def test_reject_numeric_and_scope_drift(self):
        verifier=Mock(side_effect=[self.record,dict(self.record,semantic_sha256="f"*64)])
        with self.assertRaises(ValueError):compare(self.source,self.entries,verify=verifier)
        changed=[self.entries[0],dict(self.entries[1],request=configure("standard_research",["industry"],scope_for(read(self.source),"docx")))]
        with self.assertRaises(ValueError):compare(self.source,changed,verify=Mock(return_value=self.record))
