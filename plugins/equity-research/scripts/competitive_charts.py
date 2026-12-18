"""Chart specifications for comparable sourced observations; no inferred moat scores."""
from competitive_metrics import calculate, RATIOS, AMOUNTS
from peer_selection import identity
from report_theme import TEAL,SLATE,MUTED
from report_charts import currency_scale

def latest_unambiguous(groups):
    result={}
    for metric in sorted({g["metric"] for g in groups}):
        candidates=[g for g in groups if g["metric"]==metric]
        latest=max(g["period_end"] for g in candidates)
        current=[g for g in candidates if g["period_end"]==latest]
        if len(current)==1:result[metric]=current[0]
    return result

def scale_metric(metric,values,currency):
    if metric in RATIOS:return 100,"%"
    if metric in AMOUNTS:
        factor,suffix=currency_scale(values)
        return 1/factor,currency+" "+suffix
    return 1,"x"

def chart_specs(d, plt, footer, label):
    result = calculate(d)
    subject = identity(d["security"])
    groups = [g for g in result["groups"] if g["subject_value"] is not None and g["peer_count"] >= 3]
    # Latest comparable group per metric, avoiding mixed bases.
    selected = latest_unambiguous(groups)
    for metric in ("operating_margin", "revenue_growth", "roic", "fcf_margin", "pe", "rd_intensity", "market_share", "total_return_1y"):
        if metric not in selected:
            continue
        g = selected[metric]
        def make(g=g):
            rows = sorted(g["observations"], key=lambda r:r["value"])
            fig, ax = plt.subplots(figsize=(8, 4.5))
            labels = [r["ticker"] + " (" + r["exchange"] + ")" for r in rows]
            scale,unit=scale_metric(g["metric"],[r["value"] for r in rows],g["currency"])
            bars=ax.barh(labels, [r["value"]*scale for r in rows],
                    color=[TEAL if identity(r) == subject else SLATE for r in rows])
            ax.axvline(g["statistics"]["median"]*scale, linestyle="--", color=MUTED, label="Peer median")
            ax.set_xlabel(g["metric"].replace("_"," ").title()+" ("+unit+")")
            ax.bar_label(bars,fmt="%.3g",padding=3,fontsize=8)
            ax.margins(x=.20)
            ax.set_title(g["period_end"] + " | " + g["basis"][:60] + "\n" + g["scope"][:90])
            ax.legend()
            fig.suptitle(label(d) + " | Peer benchmark")
            footer(fig, d, g["source_ids"])
            return fig
        yield "competitive-" + metric.replace("_", "-") + ".png", make
    # One trend per metric only if scope, basis and currency are identical.
    for metric in ("market_share", "operating_margin", "revenue_growth", "rd_intensity", "total_return_1y"):
        latest = selected.get(metric)
        if latest is None:
            continue
        trend = [g for g in groups if g["metric"] == metric and all(g[k] == latest[k] for k in ("basis","currency","scope"))]
        if len(trend) < 2:
            continue
        def make(trend=trend, metric=metric):
            fig, ax = plt.subplots(figsize=(8, 4.5))
            dates = [g["period_end"] for g in trend]
            keys = sorted({identity(r) for g in trend for r in g["observations"]})
            for key in keys:
                vals = [next((r["value"] for r in g["observations"] if identity(r)==key), float("nan")) for g in trend]
                ax.plot(dates, vals, marker="o", label=" / ".join(key), linewidth=2.5 if key==subject else 1)
            ax.set_ylabel(metric + " (ratio decimal)")
            ax.tick_params(axis="x", labelrotation=35)
            ax.legend(fontsize=7)
            fig.suptitle(label(d) + " | Comparable historical trend")
            footer(fig, d, sorted({s for g in trend for s in g["source_ids"]}))
            return fig
        yield "competitive-trend-" + metric.replace("_", "-") + ".png", make

    # Descriptive peer-position heatmap: exact same date and scope across rows,
    # each metric keeps its own defined basis. Never interpret high as good.
    matrix_groups = {}
    for g in groups:
        matrix_groups.setdefault((g["period_end"],g["scope"]),[]).append(g)
    candidates = []
    for key, gs in matrix_groups.items():
        by_metric = {}
        for g in gs:
            by_metric.setdefault(g["metric"], []).append(g)
        unique = [v[0] for v in by_metric.values() if len(v)==1]
        if len(unique)>=2:
            candidates.append((key,unique))
    if candidates:
        (period,scope), matrix = max(candidates, key=lambda x:(x[0][0],len(x[1]),x[0][1]))
        matrix=matrix[:12]
        keys=sorted({identity(r) for g in matrix for r in g["observations"]})
        def make_matrix():
            import numpy as np
            vals=np.full((len(matrix),len(keys)),np.nan)
            for i,g in enumerate(matrix):
                peers=[r["value"] for r in g["observations"] if identity(r)!=subject]
                for j,key in enumerate(keys):
                    row=next((r for r in g["observations"] if identity(r)==key),None)
                    if row is not None:
                        sample=peers if key==subject else [r["value"] for r in g["observations"] if identity(r) not in (subject,key)]
                        if sample:
                            vals[i,j]=(sum(v<row["value"] for v in sample)+.5*sum(v==row["value"] for v in sample))/len(sample)
            fig,ax=plt.subplots(figsize=(max(8,min(18,len(keys)*.8)),max(4,len(matrix)*.5)))
            img=ax.imshow(vals,vmin=0,vmax=1,cmap="Blues",aspect="auto")
            ax.set_xticks(range(len(keys)),[k[0]+"/"+k[1] for k in keys],rotation=45,ha="right")
            ax.set_yticks(range(len(matrix)),[g["metric"]+" | "+g["basis"][:35] for g in matrix])
            fig.colorbar(img,ax=ax,label="Descriptive peer percentile (not desirability)")
            ax.set_title(period+" | "+scope[:90]+" | blank = unavailable")
            fig.suptitle(label(d)+" | Relative peer position")
            footer(fig,d,sorted({s for g in matrix for s in g["source_ids"]}))
            return fig
        yield "competitive-peer-heatmap.png",make_matrix
    # Scatter only when both axes share period, scope and at least three peers.
    x_groups=[g for g in groups if g["metric"]=="revenue_growth"]
    y_groups=[g for g in groups if g["metric"]=="pe"]
    pairs=[(x,y) for x in x_groups for y in y_groups if x["period_end"]==y["period_end"] and x["scope"]==y["scope"]]
    if pairs:
        x,y=max(pairs,key=lambda pair:pair[0]["period_end"])
        xs={identity(r):r["value"] for r in x["observations"]}
        ys={identity(r):r["value"] for r in y["observations"]}
        common=sorted(xs.keys() & ys.keys())
        if subject in common and len(common)>=4:
            def make_scatter():
                fig,ax=plt.subplots(figsize=(8,4.5))
                for key in common:
                    ax.scatter(xs[key],ys[key],color=TEAL if key==subject else SLATE)
                    ax.annotate(key[0]+"/"+key[1],(xs[key],ys[key]),xytext=(4,4),textcoords="offset points",fontsize=8)
                ax.set_xlabel("Revenue growth (decimal) | "+x["basis"][:50])
                ax.set_ylabel("P/E (x) | "+y["basis"][:50])
                ax.set_title(x["period_end"]+" | "+x["scope"][:90])
                fig.suptitle(label(d)+" | Growth vs valuation (descriptive)")
                footer(fig,d,sorted(set(x["source_ids"]+y["source_ids"])))
                return fig
            yield "competitive-growth-valuation.png",make_scatter
