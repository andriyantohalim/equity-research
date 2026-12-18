"""Correlations on explicitly aligned, sourced changes and returns, not price levels."""
import argparse
import json
import math
from pathlib import Path
from statistics import mean
from macro_data import timestamp, numeric, source

MIN_SAMPLE = {"daily":30,"weekly":26,"monthly":24,"quarterly":20,"event":20}

def ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    result = [0.0]*len(values)
    i = 0
    while i < len(order):
        j = i+1
        while j < len(order) and values[order[j]] == values[order[i]]:
            j += 1
        for k in range(i,j):
            result[order[k]] = (i+1+j)/2
        i = j
    return result

def stats(x,y,minimum):
    n = len(x)
    result = {"n":n,"pearson":None,"spearman":None,"slope":None,"intercept":None,"r_squared":None,"p_value_iid":None,"slope_ci95_iid":None}
    if n < minimum:
        return dict(result,status="insufficient_sample")
    def moments(a,b):
        ma,mb=mean(a),mean(b)
        xx=sum((v-ma)**2 for v in a)
        yy=sum((v-mb)**2 for v in b)
        xy=sum((v-ma)*(w-mb) for v,w in zip(a,b))
        return ma,mb,xx,yy,xy
    mx,my,xx,yy,xy=moments(x,y)
    if not xx or not yy:
        return dict(result,status="constant_series")
    r=max(-1.,min(1.,xy/math.sqrt(xx*yy)))
    _,_,rx,ry,rxy=moments(ranks(x),ranks(y))
    slope=xy/xx
    result.update(status="descriptive",pearson=r,spearman=max(-1.,min(1.,rxy/math.sqrt(rx*ry))),slope=slope,intercept=my-slope*mx,r_squared=r*r)
    try:
        from scipy.stats import t
    except ImportError:
        return dict(result,inference="unavailable: scipy not installed")
    se=math.sqrt(max(0.,yy-xy*xy/xx)/(n-2)/xx)
    if se > 0:
        q=float(t.ppf(.975,n-2))
        result.update(p_value_iid=float(2*t.sf(abs(slope/se),n-2)),slope_ci95_iid=[slope-q*se,slope+q*se])
    result["inference"]="IID-only exploratory; autocorrelation, heteroskedasticity and multiple testing not corrected"
    return result

def calculate(payload):
    if set(payload)!={"as_of","benchmark","indicator","frequency","transform","unit","pairs"}:
        raise ValueError("invalid correlation envelope")
    cutoff=timestamp(payload["as_of"])
    freq=payload["frequency"]
    if freq not in MIN_SAMPLE or payload["transform"] not in {"change","percent_change","surprise"}:
        raise ValueError("unsupported transform/frequency")
    if any(not isinstance(payload[k],str) or not payload[k].strip() for k in ("benchmark","indicator","unit")):
        raise ValueError("missing series identity")
    if not isinstance(payload["pairs"],list):
        raise ValueError("pairs must be list")
    rows=[]
    for row in payload["pairs"]:
        if set(row)!={"start","end","available_at","x","return","macro_source","market_source"}:
            raise ValueError("invalid pair")
        start,end,available=map(timestamp,(row["start"],row["end"],row["available_at"]))
        if not start < end <= cutoff or available > end:
            raise ValueError("future or invalid observation")
        if payload["transform"]=="surprise" and available < start:
            raise ValueError("surprise not released in return window")
        source(row["macro_source"]);source(row["market_source"])
        rows.append((start,end,numeric(row["x"]),numeric(row["return"])))
    rows.sort()
    if any(a[1]>b[0] for a,b in zip(rows,rows[1:])):
        raise ValueError("overlapping or duplicate return windows")
    def compute(seq):
        return dict(stats([r[2] for r in seq],[r[3] for r in seq],MIN_SAMPLE[freq]),start=seq[0][0].isoformat() if seq else None,end=seq[-1][1].isoformat() if seq else None)
    rolling={}
    if freq=="daily":
        for window in (60,252):
            rolling[str(window)]=[compute(rows[i-window:i]) for i in range(window,len(rows)+1)]
    return {**{k:v for k,v in payload.items() if k!="pairs"},"overall":compute(rows),"rolling_observations":rolling,"limitations":"Explicit paired nonoverlapping windows; completeness, transforms and source truth need independent verification. Association is not causation. Returns in decimal; rolling windows count observations, not calendar days."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",required=True);p.add_argument("--out",required=True)
    a=p.parse_args()
    d=calculate(json.loads(Path(a.input).read_text(encoding="utf-8")))
    Path(a.out).write_text(json.dumps(d,indent=2,allow_nan=False),encoding="utf-8")

if __name__=="__main__":
    main()
