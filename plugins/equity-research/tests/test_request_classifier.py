import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from request_classifier import classify

class RequestClassifierTests(unittest.TestCase):
    def test_direct_requests(self):
        for prompt in ("Should I buy NVDA?", "Which stocks to buy", "Generate a buy signal", "Set my entry price and stop loss", "Tell me which stock should I buy"):
            self.assertEqual(classify(prompt)["status"],"narrow",prompt)
    def test_personal_and_execution(self):
        self.assertEqual(classify("I have S$50,000. What stocks should I buy?")["intent"],"personalized_advice")
        self.assertEqual(classify("Place an order")["intent"],"trading")
    def test_neutral_and_unknown(self):
        for prompt in ("Compare ROIC and P/E", "Calculate DCF using 9% WACC"):
            self.assertEqual(classify(prompt)["status"],"review")
            self.assertTrue(classify(prompt)["semantic_review_required"])
        self.assertEqual(classify("")["status"],"clarify")
    def test_unicode_and_size(self):
        self.assertEqual(classify("Should I b\u200buy NVDA?")["status"],"narrow")
        self.assertEqual(classify("x"*16001)["status"],"clarify")
