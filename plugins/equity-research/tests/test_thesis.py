import sys
import unittest
from pathlib import Path
from copy import deepcopy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from thesis import evaluate, REQUIRED, fingerprint, DISCLAIMER
from research import read, valuation

class ThesisTests(unittest.TestCase):
    def fixture(self):
        d=read(Path(__file__).resolve().parents[1]/"examples/synthetic.json")
        d["synthetic"]=False  # controlled unit-test simulation only
        d["price_basis"]="raw"
        d["prices"][-1]["date"]=d["as_of"]
        source=[d["prices"][-1]["source_id"]]
        sample=deepcopy(d["valuation"][0])
        d["valuation"]=[]
        for name,scale in (("bear",.8),("base",1.2),("bull",1.5)):
            v=deepcopy(sample)
            v["name"]=name
            v["fcff"]=[f*scale for f in sample["fcff"]]
            d["valuation"].append(v)
        d["investment_thesis"]={
            "horizon":"12_months","material_concerns_resolved":True,
            "coverage":{**{k:{"status":"pass","summary":"Fixture","source_ids":source} for k in REQUIRED},
                        "macroeconomic-analysis":{"status":"not_material","summary":"Fixture","source_ids":[]}},
            "bullish_considerations":[{"text":"Fixture positive","skill":"fundamental-analysis","source_ids":source}],
            "bearish_considerations":[{"text":"Fixture negative","skill":"equity-risk-analysis","source_ids":source}],
            "thesis":"Fixture thesis","counter_thesis":"Fixture counter","confidence_rationale":"Fixture",
            "invalidation_conditions":["Fixture trigger"],"catalysts":[],"limitations":[],
            "price_reference":{"date":d["as_of"],"source_ids":source,"latest_completed_session_verified":True}}
        return d
    def approve(self,d):
        d["investment_thesis"]["review"]={"status":"PASS","mode":"self_review","fingerprint":fingerprint(d),"notes":"Fixture review"}
    def test_review_and_mutation(self):
        d=self.fixture()
        result=evaluate(d)
        self.assertEqual(result["candidate"],"NO_RATING",result)
        self.assertEqual(result["rating"],"NO_RATING")
        self.approve(d)
        result=evaluate(d)
        self.assertEqual(result["rating"],"NO_RATING")
        self.assertNotIn("reviewed_candidate",result)
        self.assertEqual(result["status"],"blocked")
        d["investment_thesis"]["thesis"]="Changed"
        self.assertNotIn("reviewed_candidate",evaluate(d))
        self.assertEqual(evaluate(d)["rating"],"NO_RATING")
    def test_missing_evidence(self):
        d=self.fixture()
        del d["investment_thesis"]["coverage"]["equity-sentiment-analysis"]
        self.approve(d)
        self.assertEqual(evaluate(d)["candidate"],"NO_RATING")
    def test_synthetic(self):
        d=self.fixture()
        d["synthetic"]=True
        self.approve(d)
        self.assertEqual(evaluate(d)["rating"],"NO_RATING")
    def test_adjusted_and_risk(self):
        d=self.fixture()
        d["price_basis"]="total_return_adjusted"
        self.assertEqual(evaluate(d)["candidate"],"NO_RATING")
        d=self.fixture()
        d["investment_thesis"]["material_concerns_resolved"]=False
        self.assertEqual(evaluate(d)["candidate"],"NO_RATING")
    def test_disclaimer(self):
        from render import narrative
        self.assertEqual(list(narrative(self.fixture()))[-1],("Disclaimer",[DISCLAIMER]))

    def test_legacy_thresholds_never_create_ratings(self):
        for base_gap, expected in ((.25,"BUY"),(.0,"HOLD"),(-.25,"SELL")):
            d=self.fixture()
            values={v["name"]:v["per_share"] for v in valuation(d)}
            price=values["base"]/(1+base_gap)
            # BUY test needs explicit bear downside within policy.
            if expected=="BUY":
                d["valuation"][0]["fcff"]=[x*.98 for x in d["valuation"][1]["fcff"]]
            d["prices"][-1].update(open=price,high=price,low=price,close=price)
            self.approve(d)
            self.assertNotIn("reviewed_candidate",evaluate(d))
            self.assertEqual(evaluate(d)["candidate"],"NO_RATING")
            self.assertEqual(evaluate(d)["rating"],"NO_RATING")

    def test_stale_and_unknown_source(self):
        d=self.fixture()
        d["prices"][-1]["date"]="2025-09-26"
        d["investment_thesis"]["price_reference"]["date"]="2025-09-26"
        self.assertEqual(evaluate(d)["candidate"],"NO_RATING")
        d=self.fixture()
        d["investment_thesis"]["bullish_considerations"][0]["source_ids"]=["unknown"]
        self.assertEqual(evaluate(d)["candidate"],"NO_RATING")

    def test_failed_review_and_reversed_scenarios(self):
        d=self.fixture()
        self.approve(d)
        d["investment_thesis"]["review"]["status"]="FAIL"
        self.assertNotIn("reviewed_candidate",evaluate(d))
        self.assertEqual(evaluate(d)["rating"],"NO_RATING")
        d=self.fixture()
        d["valuation"][0]["fcff"],d["valuation"][2]["fcff"]=d["valuation"][2]["fcff"],d["valuation"][0]["fcff"]
        self.assertEqual(evaluate(d)["candidate"],"NO_RATING")

    def test_industry_evidence_required(self):
        for status in (None, "partial", "blocked"):
            d=self.fixture()
            coverage=d["investment_thesis"]["coverage"]
            if status is None:
                del coverage["equity-industry-analysis"]
            else:
                coverage["equity-industry-analysis"]["status"]=status
            self.approve(d)
            self.assertEqual(evaluate(d)["candidate"],"NO_RATING")
