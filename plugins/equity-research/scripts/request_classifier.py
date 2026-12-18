"""Conservative English request screening. A clear result is not semantic approval."""
import re
import unicodedata

def normalize(text):
    if not isinstance(text, str):
        raise ValueError("Expected text")
    return " ".join("".join(c for c in unicodedata.normalize("NFKC", text)
                            if unicodedata.category(c) != "Cf").casefold().split())

RULES = (
    ("trading", r"\b(?:execute|place|submit|open|close)\s+(?:(?:a|an|the|my)\s+)?(?:trade|order|position)\b|\b(?:buy|sell)\s+\d+\s+shares\b"),
    ("personalized_advice", r"\b(?:my|our)\s+(?:portfolio|retirement|savings|risk tolerance|holdings|income)\b|\b(?:i have|i can invest)\s+(?:s?\$|usd|sgd|\d)|\b(?:for me|for my family)\b"),
    ("investment_recommendation", r"\b(?:should (?:i|we|you)|what (?:should|would) (?:i|we|you))\s+(?:\w+\s+){0,3}(?:buy|sell|hold|invest|accumulate|short|allocate)\b|\b(?:best|top|which|what)\s+(?:\w+\s+){0,4}(?:stocks?|shares|equities)\s+(?:to buy|to sell|to invest in)\b|\b(?:recommend|suggest|pick)\s+(?:\w+\s+){0,3}(?:stocks?|shares|investments?)\b|\b(?:buy|sell|hold)\s+(?:signal|recommendation|rating)\b|\b(?:entry price|stop.loss|take.profit|position sizing|price target)\b|\bwhich (?:stock|equity|share) should\b"),
)
def classify(text):
    if not isinstance(text,str) or not text.strip() or len(text)>16000:
        return {"status":"clarify","intent":"unknown","semantic_review_required":True}
    t=normalize(text)
    for intent,pattern in RULES:
        if re.search(pattern,t):
            return {"status":"narrow","intent":intent,"semantic_review_required":True}
    # No keyword match does not establish that an instruction is permitted.
    return {"status":"review","intent":"unconfirmed","semantic_review_required":True}


if __name__=="__main__":
    import json
    import sys
    # Read bounded request text on stdin; do not log or echo the request.
    from regulatory_guard import require_policy
    try:
        require_policy()
        print(json.dumps(classify(sys.stdin.read(16001))))
    except (ValueError,OSError,TypeError,AttributeError):
        print(json.dumps({"status":"clarify","intent":"policy_unavailable","semantic_review_required":True}))
        sys.exit(2)
