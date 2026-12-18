import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from service_contracts import AnalysisRequest,ReportRequest,bounded,response
class ContractsTests(unittest.TestCase):
    def test_strict_requests(self):
        row={"session":"a"*32,"commands":["fundamentals"]}
        self.assertEqual(AnalysisRequest.parse(row).commands,("fundamentals",))
        for bad in (dict(row,session="../x"),dict(row,commands=["report"]),dict(row,commands=["fundamentals","fundamentals"]),dict(row,path="/etc/passwd")):
            with self.assertRaises(ValueError):AnalysisRequest.parse(bad)
    def test_advanced_scope_not_accepted(self):
        with self.assertRaises(ValueError):ReportRequest.parse({"session":"a"*32,"format":"pdf","features":["balanced_thesis"]})
        with self.assertRaises(ValueError):bounded({"v":float("nan")})
        with self.assertRaises(ValueError):response("ready",rating="BUY")
