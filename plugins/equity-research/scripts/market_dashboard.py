"""Descriptive observed-session metrics, without trading or investment signals."""
def calculate(prices):
    if not prices:
        return {}
    current=prices[-1]
    result={"date":current["date"],"close":current["close"],"returns":{},"range":None,
            "source_ids":[current["source_id"]]}
    ids=set(result["source_ids"])
    for n in (1,5,21,63,252):
        if len(prices)>n:
            prior=prices[-n-1]
            result["returns"][n]=current["close"]/prior["close"]-1
            ids.add(prior["source_id"])
    if len(prices)>=252:
        recent=prices[-252:]
        result["range"]=(min(r["low"] for r in recent),max(r["high"] for r in recent))
        ids.update(r["source_id"] for r in recent)
    result["source_ids"]=sorted(ids)
    return result
