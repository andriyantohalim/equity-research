"""Selected research sections for chat and text-first exports; no rating or approval override.

The fixed five-format exporter remains an offline diagnostic workflow. This
path is for host-facing scoped reports. Host must observe actual consent and
perform semantic review before delivery.
"""
import argparse
from pathlib import Path
from capability_gate import decide
from report_model import build_report, RESEARCH_NOTICE, number, sourced
from regulatory_guard import check_text
from thesis import DISCLAIMER
from scoped_export import FORMATS, export

# This scope is intentionally tied to the actual listing/date/currency and output
# format. The host can show it before collecting acknowledgement.
def scope_for(d, output="markdown"):
    if output not in FORMATS:
        raise ValueError("Unsupported scoped output")
    s=d["security"]
    return " | ".join((s["issuer"],s["ticker"],s["exchange"],s["currency"],d["as_of"],output))

BASELINE=("Company Overview","Business Analysis","News and Catalysts","Risk Analysis")
FEATURE_SECTIONS={
    "fundamentals":("Fundamental Analysis",),
    "technical":("Technical Analysis",),
    "industry":("Industry Analysis",),
    "competitive":("Competitive Analysis",),
    "financial_health":("Financial Health and Earnings Quality",),
    "conditional_valuation":("Valuation Analysis",),
    "balanced_thesis":("Research Thesis","Bullish and Bearish Considerations",
                       "Catalysts and Monitoring","Thesis Invalidation Conditions","Thesis Limitations"),
    "scenarios":("Bull, Base and Bear Scenarios",),
    "monte_carlo":("Monte Carlo Valuation Sensitivity",),
}

def build_scoped_report(d, request, acknowledgement=None, ledger=None, output="markdown"):
    decision=decide(request,acknowledgement)
    if decision["status"]!="permitted":
        raise ValueError("Explicit acknowledgement required for this research scope")
    if request["scope"]!=scope_for(d,output):
        raise ValueError("Research configuration does not match the snapshot and output")
    features=set(decision["features"])
    # Competitive reports include metric-level ranks; valuation detail includes
    # scenario numbers. Reject inconsistent choices rather than leak sections.
    if ("competitive" in features)!=("objective_peer_rankings" in features):
        raise ValueError("Competitive analysis and objective peer rankings must be selected together for scoped reports")
    if "monte_carlo" in features and not {"scenarios","conditional_valuation"}<=features:
        raise ValueError("Monte Carlo requires selected conditional valuation and scenarios")
    model=build_report(d,ledger)
    allowed=set(BASELINE)
    for feature in features:
        allowed.update(FEATURE_SECTIONS.get(feature,()))
    # Preserve all material risk claims, source references and canonical disclaimer.
    # No unconstrained executive summary from the full snapshot: it may discuss
    # deliberately unselected features. No full model or sidecars are published.
    lines=["# "+d["security"]["issuer"]+" — Equity research", "",
           "As of "+d["as_of"]+" | "+("Advanced research" if request["profile"]=="advanced_research" else "Standard research"),
           "", "Selected analysis: "+", ".join(sorted(features)).replace("_"," ")+"."]
    if d.get("synthetic"):
        lines.extend(["","SYNTHETIC DEMONSTRATION — not real market data."])
    for section in model["sections"]:
        if section["title"] not in allowed:
            continue
        lines.extend(["","## "+section["title"],""])
        if section["title"]=="Valuation Analysis" and "scenarios" not in features:
            market=model["market_valuation"]
            observed=market.get("market")
            if observed:
                lines.extend([sourced("Observed market capitalization "+number(observed["market_cap"])+"; market EV "+number(observed["enterprise_value"])+"; currency "+d["security"]["currency"],observed["source_ids"]),""])
            else:
                lines.extend(["Observed market capitalization and EV unavailable.",""])
            base=next((v for v in model["valuation"] if v["name"].strip().lower()=="base"),None)
            if base:
                lines.extend([sourced("Base conditional DCF estimate: "+d["security"]["currency"]+" "+number(base["per_share"])+"/share. "+base["assumption_note"],base["source_ids"]),""])
            else:
                lines.extend(["Base conditional DCF unavailable.",""])
            lines.extend(["Conditional estimates depend on assumptions and are not predicted returns.",""])
        else:
            for paragraph in section["paragraphs"]:
                lines.extend([paragraph,""])
    lines.extend(["","## Research conclusion","",
                  RESEARCH_NOTICE,
                  "Selected scope does not establish complete research coverage or independent source verification.",
                  "Review material limitations and verify all information independently.","",
                  "## Sources",""])
    for s in d["sources"]:
        lines.append(s["id"]+": "+s["url"]+" | retrieved "+s["retrieved_at"])
    lines.extend(["","## Disclaimer","",DISCLAIMER,""])
    text="\n".join(lines)
    check_text(text)
    if "NO_RATING" in text:
        raise ValueError("Internal rating marker in reader content; regenerate neutral findings")
    return text

def main(argv=None):
    from research import read
    from audit import reject_overwrite
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",required=True)
    p.add_argument("--configuration",required=True)
    p.add_argument("--acknowledgement")
    p.add_argument("--ledger")
    p.add_argument("--out",required=True)
    p.add_argument("--format",choices=[f for f in FORMATS if f!="chat"],default="markdown")
    a=p.parse_args(argv)
    try:
        reject_overwrite(a.out,a.input,a.configuration,a.acknowledgement,a.ledger)
        target=Path(a.out)
        text=build_scoped_report(read(a.input),read(a.configuration),
            read(a.acknowledgement) if a.acknowledgement else None,
            read(a.ledger) if a.ledger else None,output=a.format)
        export(text,target,a.format)
        return 0
    except (ValueError,TypeError,KeyError,AttributeError,OSError,OverflowError,ImportError) as exc:
        print("ERROR:",exc)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
