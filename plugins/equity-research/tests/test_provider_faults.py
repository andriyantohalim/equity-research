import sys,tempfile,unittest
from pathlib import Path
from urllib.error import HTTPError
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from providers import sec_json,SEC_TICKERS
from acquisition_fallback import ProviderUnavailable
class ProviderFaultTests(unittest.TestCase):
    def check_fault(self,error,outcome,count):
        with tempfile.TemporaryDirectory() as tmp,patch("providers.urlopen",side_effect=error) as request,patch("providers.time.sleep"),patch("providers.load_policy",return_value={"execution":{"max_retries":2}}):
            with self.assertRaises(ProviderUnavailable) as caught:sec_json(SEC_TICKERS,tmp,"Fixture contact@example.org")
            self.assertEqual(caught.exception.outcome,outcome)
            self.assertEqual(request.call_count,count)
            self.assertEqual(list(Path(tmp).iterdir()),[])
    def test_access_denial_never_retried(self):
        self.check_fault(HTTPError(SEC_TICKERS,403,"denied",{},None),"access_denied",1)
    def test_rate_limit_and_timeout_bounded(self):
        self.check_fault(HTTPError(SEC_TICKERS,429,"limited",{"Retry-After":"120"},None),"rate_limited",1)
        self.check_fault(TimeoutError(),"provider_error",3)
        self.check_fault(HTTPError(SEC_TICKERS,503,"unavailable",{},None),"provider_error",3)
