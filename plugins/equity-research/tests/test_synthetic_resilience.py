import json,subprocess,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import Mock
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from acquisition_fallback import acquire,ProviderUnavailable
from synthetic_resilience import exercise
class ResilienceTests(unittest.TestCase):
    def test_conflict_is_not_missing_and_stops_fallback(self):
        later=Mock()
        first=Mock(side_effect=ProviderUnavailable("conflicting","fixture"))
        data,state=acquire([("first",first),("later",later)])
        self.assertIsNone(data)
        self.assertEqual(state["status"],"conflicting")
        later.assert_not_called()
    def test_fault_harness_e2e(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"resilience.json"
            p=subprocess.run([sys.executable,str(ROOT/"scripts/synthetic_resilience.py"),"--out",str(out)],capture_output=True,text=True,timeout=120)
            self.assertEqual(p.returncode,0,p.stderr+(out.read_text() if out.exists() else ""))
            data=json.loads(out.read_text())
            self.assertEqual(data,exercise())
            self.assertEqual(data["rating"],"NO_RATING")
            self.assertEqual(data["technical_analysis"],"withheld")
            self.assertEqual(data["conflicting_financial_analysis"],"withheld")
