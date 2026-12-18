"""Descriptive close-to-close corporate announcement study (no causal inference)."""
from bisect import bisect_left
from statistics import mean, stdev

WINDOWS=(1,5,20,60)


def daily_returns(rows, key):
    return [b[key]/a[key]-1 for a,b in zip(rows,rows[1:])]


def fit_market_model(stock, benchmark):
    if len(stock)<60 or len(stock)!=len(benchmark):
        return None
    x,y=mean(benchmark),mean(stock)
    denom=sum((v-x)**2 for v in benchmark)
    if denom<=1e-15:
        return None
    beta=sum((a-x)*(b-y) for a,b in zip(benchmark,stock))/denom
    return y-beta*x,beta


def excess_return(a,b,c,d):
    stock, benchmark = b/a-1, d/c-1
    return stock, benchmark, stock-benchmark


def calculate(payload):
    from corporate_events import timestamp
    study=payload.get("market_study")
    if study is None:
        return None
    sources={s["id"]:timestamp(s["available_at"]) for s in payload["sources"]}
    cutoff=timestamp(payload["as_of"])
    def refs(ids,at):
        if any(s not in sources or sources[s]>at for s in ids):
            raise ValueError("Market study source unresolved or future")
    refs(study["calendar_source_ids"],cutoff)
    rows=study["sessions"]
    closes=[timestamp(r["close_at"]) for r in rows]
    if any(a>=b for a,b in zip(closes,closes[1:])) or any(t>cutoff for t in closes):
        raise ValueError("Sessions must be unique, ordered and within cutoff")
    for r,t in zip(rows,closes):
        # Provider publication can follow the close; it must precede the research cutoff.
        refs(r["source_ids"],cutoff)
    announced=[(timestamp(e["available_at"]),e) for e in payload["events"] if e["status"] not in ("rumor","disputed")]
    # First verified public availability, not deal completion, anchors each update.
    out=[]
    for t,e in announced:
        i=bisect_left(closes,t)-1
        result={"id":e["id"],"available_at":e["available_at"],"windows":{}}
        fit=None
        # Exclude the five pre-release sessions from the estimation interval.
        if i>=65 and t not in closes:
            history=rows[max(0,i-125):i-4]
            fit=fit_market_model(daily_returns(history,"stock_close"),daily_returns(history,"benchmark_close"))
        if i>=5 and t not in closes:
            result["pre_event_5_session_return"]=rows[i]["stock_close"]/rows[i-5]["stock_close"]-1
            result["pre_event_source_ids"]=sorted(set(study["calendar_source_ids"]+[s for r in rows[i-5:i+1] for s in r["source_ids"]]))
        if i>=20 and t not in closes:
            result["pre_event_daily_volatility_20"]=stdev(daily_returns(rows[i-20:i+1],"stock_close"))
            result["volatility_source_ids"]=sorted(set(study["calendar_source_ids"]+[s for r in rows[i-20:i+1] for s in r["source_ids"]]))
        for n in WINDOWS:
            if t in closes:
                result["windows"][str(n)]={"status":"ambiguous_close_timestamp"}
                continue
            if i<0 or i+n>=len(rows):
                result["windows"][str(n)]={"status":"insufficient_sessions"}
                continue
            a,b=rows[i],rows[i+n]
            overlaps=[x["id"] for other,x in announced if x["id"]!=e["id"] and closes[i]<other<=closes[i+n]]
            stock,bench,excess=excess_return(a["stock_close"],b["stock_close"],a["benchmark_close"],b["benchmark_close"])
            ids=sorted(set(study["calendar_source_ids"]+e["source_ids"]+[sid for row in rows[i:i+n+1] for sid in row["source_ids"]]))
            result["windows"][str(n)]={"status":"confounded" if overlaps else "descriptive","stock_return":stock,"benchmark_return":bench,"excess_return":excess,"overlapping_event_ids":overlaps,"source_ids":ids}
            if fit and not overlaps:
                alpha,beta=fit
                actual=daily_returns(rows[i:i+n+1],"stock_close")
                expected=daily_returns(rows[i:i+n+1],"benchmark_close")
                result["windows"][str(n)]["market_model_car"]=sum(a-alpha-beta*b for a,b in zip(actual,expected))
                result["windows"][str(n)]["market_model_source_ids"]=sorted(set(ids+[s for r in history for s in r["source_ids"]]))
                result["windows"][str(n)]["estimation_sessions"]=len(history)-1
        if i>=19 and i+1<len(rows) and t not in closes:
            prior=[r["volume"] for r in rows[i-19:i+1]]
            after=rows[i+1]["volume"]
            if after is not None and all(v is not None for v in prior) and mean(prior)>0:
                result["next_session_volume_ratio"]=after/mean(prior)
                result["volume_source_ids"]=sorted(set(study["calendar_source_ids"]+e["source_ids"]+[s for r in rows[i-19:i+2] for s in r["source_ids"]]))
        out.append(result)
    return {"benchmark":study["benchmark"],"price_basis":study["price_basis"],"events":out,"limitations":"Caller must verify consecutive joint exchange sessions and price/volume adjustment basis. Overlap includes supplied events only. Benchmark subtraction is descriptive; optional market-model CAR uses at least 60 prior daily returns ending five sessions before release and is not causal. No significance test is implied."}
