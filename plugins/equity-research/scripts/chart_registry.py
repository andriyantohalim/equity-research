"""Stable exhibit identities and editorial policy. No recommendation classification."""
from dataclasses import dataclass
import re

@dataclass(frozen=True)
class ChartSpec:
    chart_id: str
    section: str
    priority: int
    factual_brief: bool

# Order matters: specific families before broad prefixes.
FAMILIES=(
    ("corporate-timeline","Corporate Developments and Strategic Changes",80,True),
    ("corporate-","Corporate Developments and Strategic Changes",65,False),
    ("price-recent","Technical Analysis",100,True),
    ("price-technical","Technical Analysis",80,True),
    ("price-benchmark","Technical Analysis",85,True),
    ("price-risk","Risk Analysis",70,True),
    ("price-return-distribution","Risk Analysis",65,True),
    ("cash-","Financial Health and Earnings Quality",90,True),
    ("health-","Financial Health and Earnings Quality",60,False),
    ("financial-","Fundamental Analysis",90,True),
    ("earnings-","Fundamental Analysis",65,False),
    ("business-","Business Analysis",85,True),
    ("competitive-","Competitive Analysis",60,False),
    ("valuation","Valuation Analysis",70,False),
    ("dividend-","Dividend Analysis",60,False),
    ("capital-","Capital Allocation Analysis",65,False),
    ("macro-","Macroeconomic Analysis",60,False),
    ("event-price-","News and Catalysts",65,True),
    ("event-calendar","News and Catalysts",60,False),
)
def spec(filename):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*\.png",filename):
        raise ValueError("Invalid chart filename")
    for prefix,section,priority,brief in FAMILIES:
        if filename.startswith(prefix):
            return ChartSpec(filename[:-4],section,priority,brief)
    raise ValueError("Unregistered chart family: "+filename)
