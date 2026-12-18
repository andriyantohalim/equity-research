"""Research-only policy and conservative advisory text checks; not legal/semantic certification."""
import json
from pathlib import Path
from request_classifier import normalize
import re

POLICY = Path(__file__).resolve().parents[1]/"policies"/"regulatory-content.json"

def require_policy():
    p=json.loads(POLICY.read_text(encoding="utf-8"))
    if (p.get("version")!=1 or p.get("scope")!="general_research_only"
        or any(p.get(k) is not False for k in ("allow_investment_recommendations","allow_personalized_advice","allow_trade_execution"))
        or p.get("semantic_review_required") is not True or p.get("unknown_intent")!="clarify_or_narrow"):
        raise ValueError("Unsafe regulatory-content policy")
    return p

RULES = (
    ("action_directive", r"\b(?:should|must|ought to|need to|advised to|encouraged to|recommend(?:s|ed)? (?:that )?(?:you |investors )?)\s*(?:\w+\s+){0,2}(?:buy|sell|hold|accumulate|invest|short|allocate|trim|add to|reduce exposure)\b"),
    ("imperative_trade", r"(?:^|[.!?;:]\s*)\s*(?:buy|sell|accumulate|short|overweight|underweight|exit|enter)\s+(?:the\s+)?(?:shares?|stock|position|[a-z]{2,6}\b)(?:\s+(?:now|today|at|before|after)\b|\s*[.!?;]|$)|\b(?:buy|sell|accumulate|short)\s+(?:the\s+)?(?:shares?|stock)\s+(?:now|today|at)\b"),
    ("implicit_recommendation", r"\b(?:strong buy|strong sell|must.buy|no.brainer|attractive investment opportunity|compelling buying opportunity|ideal entry point|best stock to buy|worth buying|worth accumulating|load up on|back up the truck)\b|\b(?:accumulate|buy|sell)\s+(?:on dips|the dip|at current prices?|before earnings)\b"),
    ("personal_suitability", r"\b(?:suitable|ideal|perfect|appropriate)\s+for\s+(?:your|you|my)\b|\b(?:allocate|invest|put)\s+\d+(?:\.\d+)?\s*%\s+(?:of\s+)?(?:your|my|the portfolio)\b"),
    ("trade_parameters", r"\b(?:recommended|suggested|set your)\s+(?:entry|exit|stop.loss|take.profit|position size)\b|\b(?:entry price|stop.loss|take.profit)\s*[:=]\s*(?:[a-z]{3}\s*)?[$€£]?\d"),
    ("rating_field", r"\b(?:our|my|final|provisional|investment)\s+(?:rating|recommendation)\s*(?::|=|is)\s*(?:strong\s+)?(?:buy|sell|hold|accumulate|overweight|underweight)\b"),
)
def findings(text):
    t=normalize(text)
    return [code for code,pattern in RULES if re.search(pattern,t)]

def check_text(text):
    require_policy()
    if findings(text):
        raise ValueError("Advisory content suspected; withhold or regenerate neutral research")
    # No match is not semantic clearance; host must independently review.

def check_tree(value):
    require_policy()
    def walk(v):
        if isinstance(v,str):
            if findings(v):
                raise ValueError("Advisory content suspected; withhold or regenerate neutral research")
        elif isinstance(v,dict):
            for child in v.values():
                walk(child)
        elif isinstance(v,list):
            for child in v:
                walk(child)
    walk(value)

def check_snapshot(snapshot):
    # Do not scan raw source metadata as though it were our own narrative.
    check_tree({k:v for k,v in snapshot.items() if k!="sources"})

