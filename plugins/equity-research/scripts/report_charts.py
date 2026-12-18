"""Reusable chart helpers for portable, deterministic research exhibits."""
import math
from report_theme import NAVY, CHART_DPI, mpl_style

def chart_section(filename):
    from chart_registry import spec
    return spec(filename).section

def save_chart(plt, path, make):
    # Close even partially constructed figures if a chart factory fails.
    existing=set(plt.get_fignums())
    try:
        with plt.rc_context(mpl_style()):
            fig=make()
            fig.savefig(path,dpi=CHART_DPI,bbox_inches="tight",facecolor="white")
    finally:
        for num in set(plt.get_fignums())-existing:
            plt.close(num)

def annotate_bars(ax, bars, fmt="{:,.2f}"):
    values=[b.get_width() for b in bars]
    labels=[fmt.format(v) if math.isfinite(v) else "" for v in values]
    ax.bar_label(bars,labels=labels,padding=4,fontsize=8,color=NAVY)
    ax.margins(x=.20)

def currency_scale(values):
    max_abs=max((abs(v) for v in values if v is not None and math.isfinite(v)),default=0)
    for factor,suffix in ((1e12,"tn"),(1e9,"bn"),(1e6,"m"),(1e3,"k")):
        if max_abs>=factor:
            return factor,suffix
    return 1,""
