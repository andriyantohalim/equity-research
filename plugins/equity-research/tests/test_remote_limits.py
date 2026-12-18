import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from remote_limits import Limits
from remote_dashboard import render
class LimitTests(unittest.TestCase):
    def test_rate_concurrency_and_release(self):
        clock=[0];lim=Limits(None,clock=lambda:clock[0],per_minute=2,concurrency=1)
        self.assertTrue(lim.acquire("a"));self.assertFalse(lim.acquire("b"));lim.release("a")
        self.assertTrue(lim.acquire("a"));lim.release("a");self.assertFalse(lim.acquire("a"))
        self.assertTrue(lim.acquire("b"));lim.release("b")
        clock[0]=60;self.assertTrue(lim.acquire("a"));lim.release("a")
    def test_dashboard_escapes(self):
        self.assertNotIn("<script>",render({"status":"<script>"}))
