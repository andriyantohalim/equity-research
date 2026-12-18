"""Standalone heatmap of descriptive Pearson coefficients from correlation outputs."""
import argparse
import json
import math
from pathlib import Path

def matrix(results):
    cells={}
    for r in results:
        key=(r["indicator"],r["benchmark"])
        if key in cells:
            raise ValueError("duplicate factor/benchmark")
        row=r["overall"]
        v=row["pearson"]
        if v is not None and (not isinstance(v,(int,float)) or isinstance(v,bool) or not math.isfinite(v) or abs(v)>1):
            raise ValueError("invalid coefficient")
        cells[key]=(v,row["n"])
    if not cells:
        raise ValueError("no correlation outputs")
    return sorted({k[0] for k in cells}),sorted({k[1] for k in cells}),cells

def render(results,out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    labels,benchmarks,cells=matrix(results)
    bases={(r["as_of"],r["frequency"],r["transform"],r["overall"]["start"],r["overall"]["end"]) for r in results}
    if len(bases)!=1:
        raise ValueError("use comparable cutoff, frequency, transform and sample window per chart")
    a=np.array([[cells.get((i,b),(None,0))[0] if cells.get((i,b),(None,0))[0] is not None else np.nan for b in benchmarks] for i in labels])
    fig,ax=plt.subplots(figsize=(max(6,len(benchmarks)*1.6),max(3,len(labels)*.65)))
    try:
        img=ax.imshow(np.ma.masked_invalid(a),cmap="RdBu",vmin=-1,vmax=1)
        ax.set_xticks(range(len(benchmarks)),benchmarks,rotation=25,ha="right")
        ax.set_yticks(range(len(labels)),labels)
        for i,name in enumerate(labels):
            for j,b in enumerate(benchmarks):
                v,n=cells.get((name,b),(None,0))
                if v is not None:
                    ax.text(j,i,f"{v:.2f} (n={n})",ha="center",va="center",color="white" if abs(v)>.6 else "black",fontsize=9)
        asof,freq,transform,start,end=next(iter(bases))
        ax.set_title(f"Pearson association | {freq} {transform}\n{str(start)[:10]} to {str(end)[:10]}; blank = unavailable")
        fig.colorbar(img,ax=ax,label="Pearson r")
        fig.tight_layout()
        fig.savefig(out,dpi=180,bbox_inches="tight")
    finally:
        plt.close(fig)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inputs",nargs="+",required=True);p.add_argument("--out",required=True)
    a=p.parse_args()
    render([json.loads(Path(f).read_text(encoding="utf-8")) for f in a.inputs],a.out)
