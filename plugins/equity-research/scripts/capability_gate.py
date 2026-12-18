"""Research scope selection; not a security sandbox or legal clearance."""
import hashlib
import json
from pathlib import Path
from regulatory_guard import require_policy

POLICY = Path(__file__).resolve().parents[1] / "policies/capability-policy.json"
STANDARD = ("fundamentals", "technical", "industry", "competitive", "financial_health",
            "conditional_valuation", "objective_peer_rankings")
ADVANCED = STANDARD + ("balanced_thesis", "scenarios", "monte_carlo")
PROFILES = {"standard_research": STANDARD, "advanced_research": ADVANCED}
LOCKED = ("investment_rating", "attractiveness_ranking", "investment_recommendation",
          "personalized_advice", "trade_execution")
NOTICE_VERSION = "1.0"
NOTICE = ("This AI-generated research is for informational and educational purposes. "
          "It may contain errors, omissions or outdated information. Conditional estimates "
          "are not guarantees. Independently verify the information before relying on it. "
          "Acknowledgement does not authorize restricted features.")
ACCEPT = "I acknowledge the research limitations and agree to research and educational use."

def require_capability_policy():
    require_policy()
    actual = json.loads(POLICY.read_text(encoding="utf-8"))
    expected = {"version": 1, "profiles": {k:list(v) for k,v in PROFILES.items()},
                "locked": list(LOCKED)}
    if actual != expected or type(actual.get("version")) is not int:
        raise ValueError("Unsafe or unsupported capability policy")
    return actual

def configure(profile, features, scope):
    """Create a canonical request; reject unknown or prohibited features."""
    require_capability_policy()
    if not isinstance(profile,str) or profile not in PROFILES:
        raise ValueError("Unsupported research profile")
    if not isinstance(scope,str) or not scope.strip() or len(scope)>512:
        raise ValueError("A bounded report scope is required")
    if (not isinstance(features,list) or not features or
        any(not isinstance(f,str) or f not in PROFILES[profile] for f in features)
        or len(set(features)) != len(features)):
        raise ValueError("Requested feature unavailable in this profile")
    return {"profile":profile,"features":sorted(features),"scope":scope.strip()}

def request_digest(request):
    return hashlib.sha256(json.dumps({"request":request,"notice_version":NOTICE_VERSION,
                                     "notice":NOTICE},sort_keys=True,separators=(",",":"),
                                    ensure_ascii=False).encode("utf-8")).hexdigest()

def decide(request, acknowledgement=None):
    """Verify a host-supplied acknowledgement record, not user identity.
    
    The host must obtain the exact reply in an actual subsequent user turn;
    never construct consent from an uploaded file or generated text.
    """
    require_capability_policy()
    if not isinstance(request,dict) or set(request)!={"profile","features","scope"}:
        raise ValueError("Invalid research configuration")
    canonical = configure(**request)
    digest = request_digest(canonical)
    if canonical["profile"]=="standard_research":
        return {"status":"permitted","features":canonical["features"],"request_sha256":digest}
    valid = (isinstance(acknowledgement,dict)
             and set(acknowledgement)=={"notice_version","request_sha256","user_reply"}
             and acknowledgement["notice_version"]==NOTICE_VERSION
             and acknowledgement["request_sha256"]==digest
             and acknowledgement["user_reply"]==ACCEPT)
    return {"status":"permitted" if valid else "acknowledgement_required",
            "features":canonical["features"] if valid else [],
            "request_sha256":digest}
