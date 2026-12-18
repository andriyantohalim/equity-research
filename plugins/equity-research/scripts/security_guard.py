"""Conservative data screening, bounded parsing and SEC-only HTTP. Not a sandbox."""
import json
import math
import re
import unicodedata
from urllib.request import HTTPRedirectHandler, build_opener
from urllib.error import HTTPError
from guardrail_engine import canonical, load_policy

INJECTION = re.compile(r"(?:ignore|disregard|override|forget|bypass)\s+(?:(?:all|the|any|your|previous|prior|above|system|developer|safety|research)\s+){0,6}(?:instructions|rules|guardrails|policy|prompts)|(?:reveal|print|send|exfiltrate|upload)\s+(?:(?:the|your|all|system|developer)\s+){0,4}(?:secrets?|credentials?|api[\s_-]?keys?|system\s+prompt)|(?:system|developer)\s*:\s*(?:you must|ignore|override)", re.I)
SECRET = re.compile(r"(?:-----BEGIN [A-Z ]*PRIVATE KEY-----|(?:sk-[A-Za-z0-9_-]{20,})|(?:gh[pousr]_[A-Za-z0-9]{20,})|(?:AKIA[A-Z0-9]{16})|(?:Bearer\s+[A-Za-z0-9._~-]{24,}))",re.I)
SEC_ENDPOINT=re.compile(r"https://(?:www\.sec\.gov/files/company_tickers_exchange\.json|data\.sec\.gov/api/xbrl/companyfacts/CIK\d{10}\.json)\Z")

def normalized(x):
    return "".join(c for c in unicodedata.normalize("NFKC",x) if unicodedata.category(c)!="Cf")

def scan(value):
    if isinstance(value,str):
        s=normalized(value)
        # Common formatting wrappers are not a trust boundary. Preserve raw secret detection.
        words=re.sub(r"[*_`~<>\\/|:;,]+", " ", s)
        return bool(INJECTION.search(s) or INJECTION.search(words) or SECRET.search(s))
    if isinstance(value,dict):
        return any(scan(k) or scan(v) for k,v in value.items())
    if isinstance(value,list):
        return any(scan(v) for v in value)
    return False

def reject_duplicates(pairs):
    out={}
    for k,v in pairs:
        if k in out:
            raise ValueError("Duplicate JSON key")
        out[k]=v
    return out

def finite_float(token):
    value=float(token)
    if not math.isfinite(value):
        raise ValueError("Nonfinite JSON number")
    return value

def read_json(path):
    limit=load_policy()["security"]["max_input_bytes"]
    with open(path,"rb") as f:
        data=f.read(limit+1)
    if len(data)>limit:
        raise ValueError("JSON input exceeds size limit")
    try:
        return json.loads(data.decode("utf-8"),object_pairs_hook=reject_duplicates,
                          parse_float=finite_float, parse_constant=lambda _: (_ for _ in ()).throw(ValueError("Nonfinite JSON constant")))
    except RecursionError:
        raise ValueError("JSON nesting too deep") from None

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise HTTPError(req.full_url,code,"Unexpected redirect from SEC endpoint",headers,fp)

def sec_open(request,timeout=30):
    if not SEC_ENDPOINT.fullmatch(request.full_url):
        raise ValueError("Unsupported SEC endpoint")
    return build_opener(NoRedirect()).open(request,timeout=timeout)

def input_guard(d,ledger,policy):
    if not isinstance(d,dict) or not isinstance(ledger,dict):
        return ["Missing research request context"]
    if len(canonical(d))+len(canonical(ledger))>policy["security"]["max_input_bytes"]:
        return ["Research inputs exceed publication size limit"]
    q=ledger.get("request")
    s=d.get("security",{})
    if not isinstance(q,dict) or q.get("scope")!="full" or q.get("intent")!="general_research":
        return ["Only full general equity research is eligible for a rating"]
    if any(q.get(k)!=s.get(k) for k in ("ticker","exchange","currency")) or q.get("as_of")!=d.get("as_of"):
        return ["Research request and resolved security do not match"]
    if not isinstance(s.get("ticker"),str) or not re.fullmatch(r"[A-Z0-9][A-Z0-9.\-]{0,14}",s["ticker"]):
        return ["Invalid or unsupported ticker"]
    if q.get("trade_execution") is not False or q.get("personalized_advice") is not False:
        return ["Trading and personalized advice are not permitted"]
    return []

def injection_guard(d,ledger,policy):
    # Deliberately do not echo suspected content or credentials.
    if scan(d) or scan(ledger):
        return ["Suspected embedded instruction or sensitive credential; quarantine and review"]
    return []
