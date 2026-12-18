"""Evidence receipts are structural checks, not proof of truth. Trusted review signs them."""
import datetime as dt
import hashlib
import re
from urllib.parse import urlsplit
from guardrail_engine import digest

SHA=re.compile(r"^[0-9a-f]{64}$")
KINDS={"regulatory","issuer","exchange","market_provider","government","research","news","social","other"}
PRIMARY={"regulatory","issuer","exchange","market_provider","government"}

def is_sha(x):
    return isinstance(x,str) and bool(SHA.fullmatch(x))

def text(x):
    return isinstance(x,str) and bool(x.strip())

def targets(d):
    """Exact JSON pointers to material inputs; a price series is a single dataset."""
    rows={}
    def add(path,value,ids):
        rows[path]=(value,sorted(set(ids)))
    for i,x in enumerate(d.get("financials",[])):
        add("/financials/"+str(i),x,[x["source_id"],*x.get("supporting_source_ids",[])])
    if d.get("prices"):
        add("/prices",d["prices"],[x["source_id"] for x in d["prices"]])
    for key in ("valuation","relative_valuation","executive_summary"):
        for i,x in enumerate(d.get(key,[])):
            if x.get("source_ids"):
                add("/"+key+"/"+str(i),x,x["source_ids"])
    if d.get("market_valuation"):
        x=d["market_valuation"]
        add("/market_valuation",x,x["source_ids"])
    from advanced_analysis import evidence_targets
    for path,value,ids in evidence_targets(d):
        add(path,value,ids)
    if "financial_health" in d:
        x=d["financial_health"]
        for key in ("sector","currency","available_on","basis_note"):
            add("/financial_health/"+key,x[key],x["source_ids"])
        if not x["annual"]:
            add("/financial_health/annual",x["annual"],x["source_ids"])
        for i,row in enumerate(x["annual"]):
            add(f"/financial_health/annual/{i}",row,row["source_ids"])
    if "dividend_analysis" in d:
        x=d["dividend_analysis"]
        # Each receipt points to the exact value in the snapshot, including explicit coverage assertions.
        for key in ("currency","share_basis","sector_basis","coverage_status","coverage_start","coverage_end","available_on","basis_note"):
            add("/dividend_analysis/"+key,x[key],x["source_ids"])
        if not x["events"]:
            add("/dividend_analysis/events",x["events"],x["source_ids"])
        for key in ("events","capital","stress"):
            for i,row in enumerate(x.get(key,[])):
                add(f"/dividend_analysis/{key}/{i}",row,row["source_ids"])
        for key in ("forward","current_shares","ddm"):
            if key in x:
                add("/dividend_analysis/"+key,x[key],x[key]["source_ids"])
    if "competitive_analysis" in d:
        comp=d["competitive_analysis"]
        for key in ("peers","observations"):
            for i,row in enumerate(comp.get(key,[])):
                add(f"/competitive_analysis/{key}/{i}",row,row["source_ids"])
        strategy=comp.get("strategy",{})
        strategy_ids=[]
        for key in ("moat","forces","swot"):
            for i,row in enumerate(strategy.get(key,[])):
                add(f"/competitive_analysis/strategy/{key}/{i}",row,row["source_ids"])
                strategy_ids.extend(row["source_ids"])
        if strategy_ids:
            add("/competitive_analysis/strategy/moat_conclusion",strategy["moat_conclusion"],strategy_ids)
    for i,s in enumerate(d.get("sections",[])):
        for j,x in enumerate(s["claims"]):
            if x.get("source_ids"):
                add(f"/sections/{i}/claims/{j}",x,x["source_ids"])
    if "corporate_events" in d:
        x=d["corporate_events"]
        ids=[s["id"] for s in x["sources"]]
        if ids:
            add("/corporate_events",x,ids)
    for key in ("events","macro_observations","earnings_consensus","business_segments","benchmark_prices"):
        for i,row in enumerate(d.get(key,[])):
            add(f"/{key}/{i}",row,row["source_ids"])
    t=d.get("investment_thesis") or {}
    for key in ("bullish_considerations","bearish_considerations"):
        for i,x in enumerate(t.get(key,[])):
            add("/investment_thesis/"+key+"/"+str(i),x,x["source_ids"])
    for key,x in t.get("coverage",{}).items():
        if x.get("source_ids"):
            add("/investment_thesis/coverage/"+key,x,x["source_ids"])
    return rows

def evidence_template(d):
    return {"version":1,"sources":{x["id"]:{"url":x["url"],"retrieved_at":x["retrieved_at"],"kind":None,"content_sha256":None} for x in d["sources"]},
            "items":{path:{"value_sha256":digest(value),"source_ids":ids,"status":"unreviewed","conflicts":[],"supports":[]} for path,(value,ids) in targets(d).items()}}

def source_guard(d,ledger,policy):
    if not isinstance(ledger,dict) or not isinstance(ledger.get("source_evidence"),dict):
        return ["Source evidence manifest not supplied"]
    evidence=ledger["source_evidence"]
    sources={x["id"]:x for x in d["sources"]}
    receipts=evidence.get("sources")
    items=evidence.get("items")
    expected=targets(d)
    issues=[]
    if evidence.get("version")!=1 or not isinstance(receipts,dict) or not isinstance(items,dict):
        return ["Invalid source evidence manifest"]
    if set(receipts)!=set(sources) or set(items)!=set(expected):
        issues.append("Source receipts or evidence targets do not exactly cover snapshot")
    if not sources or len(sources)>policy["security"]["max_sources"]:
        issues.append("Missing or excessive sources")
    for sid,source in sources.items():
        rec=receipts.get(sid,{})
        u=urlsplit(source["url"])
        stamp=dt.datetime.fromisoformat(source["retrieved_at"].replace("Z","+00:00"))
        if (u.scheme!="https" or not u.hostname or u.username or u.password or u.query or u.fragment or stamp>dt.datetime.now(dt.timezone.utc)):
            issues.append("Unsafe source URL or invalid retrieval time: "+sid)
        if not isinstance(rec,dict) or rec.get("url")!=source["url"] or rec.get("retrieved_at")!=source["retrieved_at"] or rec.get("kind") not in KINDS or not is_sha(rec.get("content_sha256")):
            issues.append("Missing or mismatched source capture receipt: "+sid)
    for path,(value,ids) in expected.items():
        row=items.get(path,{})
        if not isinstance(row,dict) or row.get("value_sha256")!=digest(value) or row.get("source_ids")!=ids or row.get("status")!="supported" or row.get("conflicts")!=[]:
            issues.append("Unverified or conflicting evidence: "+path)
            continue
        supports=row.get("supports")
        if not isinstance(supports,list) or not supports or any(not isinstance(x,dict) for x in supports):
            issues.append("Missing supporting evidence: "+path)
            continue
        if {x.get("source_id") for x in supports}!=set(ids):
            issues.append("Supporting source mismatch: "+path)
        for x in supports:
            excerpt=x.get("excerpt")
            if not text(x.get("locator")) or not text(excerpt) or len(excerpt)>policy["security"]["max_evidence_excerpt_chars"] or x.get("excerpt_sha256")!=digest(excerpt):
                issues.append("Invalid excerpt or locator: "+path)
        if (path.startswith(("/financials/","/prices","/market_valuation","/financial_health/")) or (path.startswith("/advanced_analysis/") and not path.startswith("/advanced_analysis/monte_carlo/")) or (path.startswith("/dividend_analysis/") and not path.startswith(("/dividend_analysis/stress/","/dividend_analysis/ddm")))) and not any(isinstance(receipts.get(s),dict) and receipts[s].get("kind") in PRIMARY for s in ids):
            issues.append("Primary or authorized market evidence required: "+path)
    return issues

def capture_receipt(path,source,kind,policy):
    """Compute a receipt from a locally captured, authorized source, not from a guessed URL."""
    if kind not in KINDS:
        raise ValueError("Unknown evidence category")
    limit=policy["security"]["max_input_bytes"]
    with open(path,"rb") as f:
        raw=f.read(limit+1)
    if not raw or len(raw)>limit:
        raise ValueError("Empty or excessive source capture")
    return {"url":source["url"],"retrieved_at":source["retrieved_at"],"kind":kind,"content_sha256":hashlib.sha256(raw).hexdigest()}

def verify_text_capture(path,receipt,excerpts,policy):
    """Check exact byte hash and literal UTF-8 excerpts where applicable.
    For PDFs/structured providers review original bytes and extraction separately.
    """
    expected=capture_receipt(path,receipt,receipt["kind"],policy)
    if expected!=receipt:
        return False
    with open(path,"rb") as f:
        raw=f.read(policy["security"]["max_input_bytes"]+1)
    if hashlib.sha256(raw).hexdigest()!=receipt["content_sha256"]:
        return False
    try:
        text_content=raw.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return bool(excerpts) and all(isinstance(x,str) and x and x in text_content for x in excerpts)
