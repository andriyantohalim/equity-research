"""Canonical executive-first report; no new financial research or rating override."""
import argparse
from research import read, write, validate, valuation
from valuation_metrics import calculate
from dividend_metrics import calculate as calculate_dividends
from financial_health import calculate as calculate_health
from competitive_metrics import calculate as calculate_competitive
from advanced_analysis import FEATURES as ADVANCED_FEATURES, calculate as calculate_advanced, report_lines as advanced_lines
from thesis import evaluate, DISCLAIMER
from publication import authorize
from output_guard import ensure_safe_output
from audit import reject_overwrite

RESEARCH_NOTICE="This report provides research information and does not assign an investment rating."

FRONT=("Executive Summary","Research Thesis","Bullish and Bearish Considerations","Bull, Base and Bear Scenarios","Research Conclusion")
DETAIL=(
 ("company","Company Overview",None),
 ("fundamental","Fundamental Analysis","fundamental-analysis"),
 ("financial_health","Financial Health and Earnings Quality","equity-financial-health-analysis"),
 ("business","Business Analysis","business-analysis"),
 ("corporate_events","Corporate Developments and Strategic Changes","equity-corporate-event-analysis"),
 ("industry","Industry Analysis","equity-industry-analysis"),
 ("competitive","Competitive Analysis","equity-competitive-analysis"),
 ("technical","Technical Analysis","technical-analysis"),
 ("dividend","Dividend Analysis","equity-dividend-analysis"),
 ("valuation","Valuation Analysis","equity-valuation"),
 ("news","News and Catalysts","equity-news-analysis"),
 ("sentiment","Sentiment Analysis","equity-sentiment-analysis"),
 ("macro","Macroeconomic Analysis","macroeconomic-analysis"),
 ("risk","Risk Analysis","equity-risk-analysis")) + tuple(("advanced_"+key,title,skill) for key,(title,skill,_) in ADVANCED_FEATURES.items())
IDS={x[0] for x in DETAIL}
ALIASES={"company overview":"company","fundamental analysis":"fundamental","financial health and earnings quality":"financial_health","business analysis":"business",
         "business and competitive analysis":"business","industry analysis":"industry","competitive analysis":"competitive","technical analysis":"technical","dividend analysis":"dividend","valuation analysis":"valuation",
         "corporate developments and strategic changes":"corporate_events","news analysis":"news","news and catalysts":"news","sentiment analysis":"sentiment",
         "macroeconomic analysis":"macro","risk analysis":"risk"}
ALIASES.update({title.lower():"advanced_"+key for key,(title,_,_) in ADVANCED_FEATURES.items()})

def nonempty(x):
    return isinstance(x,str) and bool(x.strip())

def number(x):
    return "Unavailable" if x is None else format(x,",.8g") if type(x) in (int,float) else str(x)

def pct(x):
    return "Unavailable" if x is None else format(x,".2%")

def sourced(text,ids):
    return text+" (sources: "+(", ".join(ids) if ids else "explicit assumption; no external source")+")"

def section_id(s):
    return s.get("section_id") or ALIASES.get(s["title"].strip().lower())

def validate_report_inputs(d):
    """Validate optional report-specific fields without requiring new fields on legacy snapshots."""
    errors=[]
    known={s["id"] for s in d["sources"]}
    summary=d.get("executive_summary",[])
    if not isinstance(summary,list):
        errors.append("executive_summary must be an array of sourced claims")
        summary=[]
    for claim in summary:
        if not isinstance(claim,dict) or not nonempty(claim.get("text")) or claim.get("kind") not in ("fact","assumption","estimate","opinion"):
            errors.append("Invalid executive summary claim")
            continue
        refs=claim.get("source_ids")
        if not isinstance(refs,list) or not refs or any(not isinstance(x,str) or x not in known for x in refs):
            errors.append("Executive summary requires known source IDs")
    for sec in d.get("sections",[]):
        if "section_id" in sec and (not isinstance(sec["section_id"],str) or sec["section_id"] not in IDS):
            errors.append("Unknown report section_id")
    return errors

def claims(rows):
    return [sourced("["+x["kind"]+"] "+x["text"],x["source_ids"]) for x in rows]

def coverage_line(t,key):
    c=t.get("coverage",{})
    c=c.get(key,{}) if isinstance(c,dict) else {}
    if not isinstance(c,dict) or not nonempty(c.get("summary")):
        return None
    refs=c.get("source_ids")
    ids=t.get("_known_sources",set())
    if not isinstance(refs,list) or any(not isinstance(x,str) or x not in ids for x in refs):
        return None
    status=c.get("status")
    if status not in ("pass","partial","blocked","not_material"):
        return None
    if status=="pass" and not refs:
        return None
    return str(status).upper()+": "+sourced(c["summary"],refs) if refs else str(status).upper()+": "+c["summary"]+" (coverage limitation)"

def build_report(d,ledger=None):
    ensure_safe_output(d,ledger)
    gate=validate(d)
    if gate["errors"]:
        raise ValueError("; ".join(gate["errors"]))
    t=d.get("investment_thesis")
    t=dict(t) if isinstance(t,dict) else {}
    t["_known_sources"]={s["id"] for s in d["sources"]}
    result=evaluate(d)
    vals=valuation(d)
    market=calculate(d)
    dividends=calculate_dividends(d)
    health=calculate_health(d)
    competitive=calculate_competitive(d)
    advanced=calculate_advanced(d)
    by_id={k:[] for k in IDS}
    other=[]
    for s in d.get("sections",[]):
        key=section_id(s)
        rows=claims(s["claims"])
        if key in IDS:
            by_id[key].extend(rows)
        else:
            other.extend([s["title"]+": "+x for x in rows])
    summary_claims=claims(d.get("executive_summary",[]))
    readiness=authorize(d,ledger)
    issues=readiness["issues"]
    rating=readiness["rating"]
    publication="research only / no rating"
    currency=d["security"]["currency"]
    sections=[]
    def add(title,paras):
        sections.append({"title":title,"paragraphs":paras or ["Unavailable; no supported findings supplied."]})
    add(FRONT[0],[
        ("SYNTHETIC DEMONSTRATION | " if d.get("synthetic") else "")+d["security"]["issuer"]+" | "+d["security"]["ticker"]+" | "+d["security"]["exchange"]+" | "+d["as_of"]+" | "+currency,
        "Publication status: "+publication+". Structural validation: "+gate["status"]+".",
        *(summary_claims or ["Overall synthesis unavailable; see supported findings below."]),
        *[title+": "+(coverage_line(t,skill) or "Unavailable; no sourced coverage summary.") for key,title,skill in DETAIL if skill and (key!="corporate_events" or "corporate_events" in d or by_id[key])]])
    from availability import coverage_lines
    # Keep the established front-section order; disclose coverage in executive summary.
    sections[-1]["paragraphs"].extend(["Data Availability and Research Quality",*coverage_lines(d)])
    thesis=[label+": "+t[k] for k,label in (("thesis","Thesis"),("counter_thesis","Counter-thesis")) if nonempty(t.get(k))]
    # Thesis text is a proposal until the deterministic policy and workflow are approved.
    if nonempty(t.get("confidence_rationale")):
        thesis.append("Evidence-strength rationale: "+t["confidence_rationale"])
    add(FRONT[1],["Research assessment: "+publication]+(thesis or ["No supported thesis supplied."]))
    considerations=[]
    for key,name in (("bullish_considerations","Bullish"),("bearish_considerations","Bearish")):
        rows=t.get(key,[])
        good=[]
        if isinstance(rows,list):
            for x in rows:
                if isinstance(x,dict) and nonempty(x.get("text")) and isinstance(x.get("source_ids"),list) and x["source_ids"] and all(isinstance(v,str) and v in t["_known_sources"] for v in x["source_ids"]):
                    good.append(sourced(name+": "+x["text"],x["source_ids"]))
        considerations.extend(good or [name+": unavailable"])
    add(FRONT[2],considerations)
    scenario_lines=[]
    by_name={x["name"].strip().lower():x for x in vals}
    for name in ("bull","base","bear"):
        v=by_name.get(name)
        if v is None:
            scenario_lines.append(name.title()+": unavailable")
            continue
        gap=result.get("valuation_gaps",{}).get(name)
        scenario_lines.append(sourced(name.title()+": conditional DCF estimate "+currency+" "+number(v["per_share"])+"/share; DCF EV "+number(v["enterprise_value"])+"; equity value "+number(v["equity_value"])+"; gap "+pct(gap)+". "+v["assumption_note"],v["source_ids"]))
    for row in dividends["stress"]:
        scenario_lines.append(sourced("Dividend stress "+row["name"]+": FCF "+number(row["fcf"])+"; common dividends "+number(row["common_dividends"])+"; FCF payout "+pct(row["fcf_payout"])+"; cash shortfall "+number(row["cash_shortfall"])+". "+row["basis_note"],row["source_ids"]))
    add(FRONT[3],scenario_lines+["Conditional estimates, not predicted investment returns; no assigned scenario probabilities."])
    add(FRONT[4],[RESEARCH_NOTICE,"Research horizon: 12 months (analytical convention, not a price forecast); review mode: "+str(result.get("review_mode") or "not approved"),
        "Reference price: "+currency+" "+number(result.get("price"))+"; date "+str(result.get("price_date") or "unverified"),
        "Base conditional DCF estimate: "+currency+" "+number(by_name.get("base",{}).get("per_share"))+"; valuation gap "+pct(result.get("valuation_gaps",{}).get("base")),
        "Conditional valuation gap is not an expected return or an action recommendation.",
        *[x for x in dict.fromkeys(result["reasons"]+issues) if x not in ("Distribution policy disables investment ratings","Research-only distribution never authorizes ratings")]])
    for key,title,skill in DETAIL:
        paras=by_id[key][:]
        if key=="corporate_events":
            if "corporate_events" not in d and not paras:
                continue
            if "corporate_events" in d:
                from corporate_events import report_lines
                paras.extend(sourced(line,ids) if ids else line for line,ids in report_lines(d["corporate_events"]))
        if not paras:
            paras=["Detailed sourced narrative unavailable."]
        if key.startswith("advanced_"):
            feature=key[len("advanced_"):]
            paras.extend(sourced(line,ids) if ids else line for line,ids in advanced_lines(feature,advanced[feature]))
        if key=="competitive":
            if competitive["status"]=="unavailable":
                paras.append(competitive["reason"])
            else:
                paras.append("Market scope: "+competitive["market"]+"; coverage "+competitive["status"])
                for peer in competitive["peers"]:
                    paras.append(sourced(peer["issuer"]+" ("+peer["ticker"]+"/"+peer["exchange"]+"): "+peer["relationship"]+"; "+", ".join(peer["purposes"])+"; "+peer["reason"],peer["source_ids"]))
                for g in competitive["groups"]:
                    st=g["statistics"] or {}
                    paras.append(sourced(g["metric"]+" | "+g["period_end"]+" | "+g["basis"]+" | "+g["scope"]+" | "+g["currency"]+": subject "+number(g["subject_value"])+"; peer median "+number(st.get("median"))+"; n="+str(g["peer_count"])+"; peer range "+number(st.get("min"))+" to "+number(st.get("max"))+"; quartiles "+(", ".join(number(v) for v in st["quartiles"]) if st.get("quartiles") else "Unavailable")+"; descending rank "+number(st.get("subject_rank_desc"))+"; peer percentile "+pct(st.get("subject_percentile"))+"; "+", ".join(r["ticker"]+"/"+r["exchange"]+" "+number(r["value"]) for r in g["observations"]),g["source_ids"]))
                strategy=d["competitive_analysis"].get("strategy",{})
                if strategy:
                    paras.append("Qualitative moat conclusion: "+strategy["moat_conclusion"])
                    for category in ("moat","forces","swot"):
                        for row in strategy.get(category,[]):
                            paras.append(sourced(category+" / "+row["dimension"]+": "+row["assessment"]+"; "+row["evidence"]+"; counterevidence: "+row["counterevidence"]+"; trajectory "+row["trajectory"]+"; confidence "+row["confidence"]+"; indicator "+row["indicator"],row["source_ids"]))
                paras.extend(competitive["limitations"])
        if key=="financial_health":
            for name in ("altman","piotroski","beneish"):
                row=health[name]
                info=row["model"]+"; score "+number(row["score"])
                if row.get("period_end"):
                    info+="; FY ending "+row["period_end"]
                for field in ("zone","screen","observed","possible_range","cutoffs","cutoff","sensitivity_cutoff","above_sensitivity_cutoff"):
                    if row.get(field) is not None:
                        info+="; "+field.replace("_"," ")+": "+str(row[field])
                if row.get("reason"):
                    info+=". "+row["reason"]
                if row.get("limitation"):
                    info+=". "+row["limitation"]
                paras.append(sourced(info,row["source_ids"]) if row["source_ids"] else info)
                if row["components"]:
                    paras.append("Components: "+"; ".join(k+" "+number(v) for k,v in row["components"].items()))
            q=health["earnings_quality"]
            if q:
                paras.append(sourced("FY ending "+q["period_end"]+" cash conversion (CFO/continuing income) "+number(q["cash_conversion"])+
                    "x; cash-flow accruals/assets "+pct(q["cash_flow_accruals_to_assets"])+". "+q["limitation"],q["source_ids"]))
            paras.append(health["limitation"])
        if key=="dividend":
            if dividends["status"]=="unavailable":
                paras.append(dividends["reason"])
            else:
                paras.append(sourced("Dividend coverage "+dividends["status"]+"; "+dividends["coverage_start"]+" to "+dividends["coverage_end"]+
                    "; TTM ex-date regular DPS "+number(dividends["ttm_regular_dps"])+"; special DPS "+number(dividends["ttm_special_dps"])+
                    "; regular yield "+pct(dividends["ttm_regular_yield"])+"; total yield "+pct(dividends["ttm_total_yield"])+
                    "; indicated forward yield "+pct(dividends["indicated_forward_yield"])+"; raw reference price "+number(dividends["price"])+
                    " on "+str(dividends["price_date"] or "unavailable")+".",dividends["source_ids"]))
                paras.append(sourced("Regular DPS CAGR ending "+str(dividends["growth_end_year"])+": "+
                    "; ".join(k+"y "+pct(v) for k,v in dividends["growth_cagr"].items())+
                    "; observed payment streak "+number(dividends["payment_streak_years"])+" years; increase streak "+number(dividends["increase_streak_years"])+
                    " years; observed cut years "+(", ".join(map(str,dividends["cut_years"])) or "none in comparable covered years")+".",dividends["source_ids"]))
                for row in dividends["history"]:
                    paras.append(sourced(str(row["year"])+" regular DPS "+number(row["regular_dps"])+"; special DPS "+number(row["special_dps"]),dividends["source_ids"]))
                for row in dividends["capital"]:
                    paras.append(sourced(row["period_type"].upper()+" ending "+row["period_end"]+": earnings payout "+pct(row["earnings_payout"])+
                        "; FCF payout "+pct(row["fcf_payout"])+"; FCF coverage "+number(row["fcf_coverage"])+"x; cash shortfall "+number(row["cash_shortfall"])+
                        "; distributable income payout "+pct(row["distributable_income_payout"])+"; regulatory capital ratio "+pct(row["regulatory_capital_ratio"])+
                        "; net buybacks "+number(row["net_buybacks"])+"; net buyback yield "+pct(row["net_buyback_yield"])+"; shareholder yield "+pct(row["shareholder_yield"]),
                        sorted(set(row["source_ids"]+dividends["source_ids"]))))
                paras.extend(dividends["limitations"])
        if key=="valuation":
            ddm=dividends["ddm"]
            if ddm:
                paras.append(sourced("Supplemental "+ddm["method"]+" DDM fair value/share "+currency+" "+number(ddm["fair_value_per_share"])+
                    "; cost of equity "+pct(ddm["cost_of_equity"])+"; terminal dividend growth "+pct(ddm["terminal_growth"])+". "+ddm["basis_note"],ddm["source_ids"]))
                paras.append("DDM sensitivity: "+"; ".join(pct(z["cost_of_equity"])+"/"+pct(z["terminal_growth"])+": "+number(z["value"]) for z in ddm["sensitivity"]))
                paras.append("DDM is a separate conditional estimate, not an investment recommendation.")
            m=market["market"]
            if m:
                paras.append(sourced("Observed market capitalization "+currency+" "+number(m["market_cap"])+"; market EV "+number(m["enterprise_value"])+"; price "+number(m["price"])+" as of "+m["price_date"]+"; "+m["earnings_basis"]+" ending "+m["earnings_period_end"]+"; balance date "+m["balance_date"]+". "+m["basis_note"],m["source_ids"]))
                paras.append("Observed multiples: "+ "; ".join(k.upper()+" "+number(v)+"x" if v is not None else k.upper()+" unavailable" for k,v in m["multiples"].items()))
            else:
                paras.append("Observed market cap, EV and multiples unavailable: "+market["reason"])
            for v,row in zip(vals,d.get("valuation",[])):
                paras.append(sourced(v["name"]+" DCF: WACC "+pct(row["wacc"])+"; growth "+pct(row["growth"])+"; PV FCFF "+number(v["pv_fcff"])+"; terminal value (forecast end) "+number(v["terminal_value"])+"; PV terminal value "+number(v["pv_terminal_value"])+"; terminal value share "+pct(v["terminal_value_share"])+"; DCF EV "+number(v["enterprise_value"])+"; cash "+number(row["cash"])+"; debt "+number(row["debt"])+"; other equity adjustments "+number(row.get("other_equity_adjustments",0))+"; equity value "+number(v["equity_value"])+"; diluted shares "+number(row["shares"])+"; fair value/share "+number(v["per_share"])+"; reverse DCF implied terminal growth "+pct(v["implied_terminal_growth"])+". "+v["assumption_note"],v["source_ids"]))
            if not vals:
                paras.append("DCF unavailable; no valid forecast provided.")
            for rel in market["relative"]:
                paras.append(sourced("Relative "+rel["method"]+": benchmark "+number(rel["benchmark_multiple"])+"x; fair value/share "+number(rel["fair_value_per_share"])+"; gap "+pct(rel["valuation_gap"])+". "+rel["benchmark_note"],rel["source_ids"]))
            if not market["relative"]:
                paras.append("Relative valuation unavailable; no sourced comparable benchmark supplied.")
            paras.extend(market.get("limitations",[]))
        add(title,paras)
    from quantitative_report import calculate as quant_calculate, report_sections
    quantitative=quant_calculate(d)
    for title,paras in report_sections(quantitative, canonical_health='financial_health' in d):
        add(title,paras)
    if other:
        add("Other detailed research",other)
    for k,title in (("catalysts","Catalysts and Monitoring"),("invalidation_conditions","Thesis Invalidation Conditions"),("limitations","Thesis Limitations")):
        rows=t.get(k)
        if isinstance(rows,list):
            add(title,[v for v in rows if nonempty(v)])
    add("Research Methodology and Quality Review",[
        "Price basis: "+d["price_basis"]+". Monetary amounts are absolute "+currency+"; ratios use stated bases.",
        "Review status: "+result["status"]+"; publication gate: "+readiness["status"]+". Structural checks do not prove source accuracy.",
        "Policy-check completion: "+str(readiness["quality"]["score"])+"/100 (not investment confidence or probability of return).",
        *gate["warnings"],*issues])
    add("Sources",[s["id"]+": "+s["url"]+" | retrieved "+s["retrieved_at"]+(" | published "+s["published_on"] if s.get("published_on") else "") for s in d["sources"]])
    add("Disclaimer",[DISCLAIMER])
    model={"version":1,"as_of":d["as_of"],"security":d["security"],"synthetic":d.get("synthetic",False),"rating":rating,
            "publication_status":publication,"sections":sections,"valuation":vals,"market_valuation":market,"dividend_analysis":dividends,"financial_health":health,"quantitative":quantitative,"competitive_analysis":competitive,"advanced_analysis":advanced,
            "issues":issues,"quality":readiness["quality"],"guardrails":readiness["checks"],"policy_sha256":readiness["policy_hash"],"disclaimer":DISCLAIMER}
    from research_completion import assess
    model["reader_profile"]=assess(d)["suggested_report"]
    if d.get("schema_version")==2:
        from schema_validator import validate_contract
        issues=validate_contract("report.schema.json",model)
        if issues:
            raise ValueError("Report contract blocked: "+str(issues[0]))
    from regulatory_guard import check_tree
    check_tree(model["sections"])
    return model

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",required=True)
    p.add_argument("--ledger")
    p.add_argument("--out",required=True)
    a=p.parse_args()
    try:
        reject_overwrite(a.out,a.input,a.ledger)
        write(a.out,build_report(read(a.input),read(a.ledger) if a.ledger else None))
        return 0
    except (ValueError,TypeError,KeyError,AttributeError,OSError,OverflowError) as exc:
        print("ERROR:",exc)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
