import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from research import read
from mcp_application import Application
class ReviewTests(unittest.TestCase):
    def test_scope_and_evidence_binding(self):
        app=Application();self.addCleanup(app.close)
        key=app.create_research_session()["session"]
        app.ingest_research_data(key,read(ROOT/"examples/synthetic.json"))
        result=app.review_research(key,"markdown",["fundamentals"])
        self.assertEqual(result["status"],"completed")
        self.assertEqual(result["independent_review"],"not_established")
        with self.assertRaises(ValueError):app.review_research(key,"markdown",["balanced_thesis"])
        with self.assertRaises(ValueError):app.review_research(key,"markdown",["fundamentals"],{"invalid":True})
