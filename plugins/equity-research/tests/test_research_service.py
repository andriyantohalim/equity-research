import sys,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from research_service import ResearchService
class ServiceTests(unittest.TestCase):
    def test_blocked_engine_not_verified(self):
        with patch("research_service.execute",return_value={"status":"blocked"}),patch("research_service.verify_session") as verify:
            self.assertEqual(ResearchService().analyze("source","dest",["fundamentals"]),{"status":"blocked"})
            verify.assert_not_called()
    def test_generation_requires_verification(self):
        with patch("research_service.produce",return_value={"status":"completed"}),patch("research_service.report",return_value={"status":"blocked","delivery_state":"withheld"}) as check:
            self.assertEqual(ResearchService().generate("source","dest",{},fmt="pdf")["delivery_state"],"withheld")
            check.assert_called_once()
