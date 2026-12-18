"""Original institutional report design tokens; no financial decisions."""
NAVY="#17354B"
TEAL="#167D77"
SLATE="#54748A"
INK="#182B38"
MUTED="#64748B"
RULE="#D7E1E8"
PALE="#F0F5F8"
RED="#B84B50"
FONT="Arial"
CHART_DPI=300
BODY_PT=10
HEADING_PT=16
TABLE_PT=9
TITLE_PT=27
THEME_VERSION="institutional-3.0"
MARGIN_PT=48

def mpl_style():
    from cycler import cycler
    return {"font.family":"DejaVu Sans","font.size":10,"text.parse_math":False,"axes.labelcolor":INK,
            "axes.edgecolor":RULE,"axes.titlecolor":NAVY,"text.color":INK,
            "xtick.color":MUTED,"ytick.color":MUTED,"grid.color":RULE,
            "axes.spines.top":False,"axes.spines.right":False,"figure.facecolor":"white",
            "axes.prop_cycle":cycler(color=[NAVY,TEAL,SLATE,RED]),
            "axes.titleweight":"bold","axes.titlesize":12,"figure.titlesize":14,
            "figure.titleweight":"bold","legend.frameon":False,"legend.fontsize":9,
            "axes.axisbelow":True,"savefig.facecolor":"white"}
