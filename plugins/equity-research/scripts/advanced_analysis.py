"""Registry, validation and presentation of eight supplemental research methods."""
import capital_allocation
import economic_profit
import valuation_history
import growth_quality
import factor_analysis
import bank_analysis
import reit_analysis
import monte_carlo

FEATURES={
    "capital_allocation":("Capital Allocation Analysis","equity-capital-allocation-analysis",capital_allocation),
    "economic_profit":("ROIC, WACC and Economic Profit","equity-economic-profit-analysis",economic_profit),
    "valuation_history":("Historical Valuation Percentiles","equity-historical-valuation-analysis",valuation_history),
    "growth_quality":("Revenue and Earnings Growth Quality","equity-growth-quality-analysis",growth_quality),
    "factor_analysis":("Quantitative Factor Analysis","equity-factor-analysis",factor_analysis),
    "bank":("Bank Analysis","equity-bank-analysis",bank_analysis),
    "reit":("REIT Analysis","equity-reit-analysis",reit_analysis),
    "monte_carlo":("Monte Carlo Valuation Sensitivity","equity-monte-carlo-valuation",monte_carlo),
}


def calculate(d):
    data=d.get("advanced_analysis",{})
    if not isinstance(data,dict) or not set(data)<=set(FEATURES):
        raise ValueError("advanced_analysis contains invalid or unknown features")
    if len({x["sector"] for x in data.values()})>1:
        raise ValueError("advanced_analysis feature sectors conflict")
    out={key:mod.calculate(d) for key,(_,_,mod) in FEATURES.items()}
    for key,r in out.items():
        if key in data:
            x=data[key]
            r.update(currency=x["currency"],basis=x["basis"],sector=x["sector"],basis_note=x["basis_note"],
                     first_date=x["rows"][0]["date"] if x["rows"] else None,last_date=x["rows"][-1]["date"] if x["rows"] else None)
            r["source_ids"]=sorted(set(r["source_ids"]+[s for row in r["rows"] for s in row.get("source_ids",[])]))
    return out


def validate_inputs(d):
    try:
        calculate(d)
        return []
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError) as exc:
        return ["advanced_analysis: "+str(exc)]


def evidence_targets(d):
    """Each target is an exact snapshot JSON pointer, not derived values."""
    for key,x in d.get("advanced_analysis",{}).items():
        prefix="/advanced_analysis/"+key
        for name in ("currency","sector","basis","basis_note","available_on"):
            yield prefix+"/"+name,x[name],x["source_ids"]
        if not x["rows"]:
            yield prefix+"/rows",x["rows"],x["source_ids"]
        for i,row in enumerate(x["rows"]):
            yield prefix+"/rows/"+str(i),row,row["source_ids"]


def format_value(x):
    if x is None:
        return "Unavailable"
    if isinstance(x,dict):
        return ", ".join(k+"="+format_value(v) for k,v in x.items()) or "Unavailable"
    if type(x) in (int,float):
        return format(x,".6g")
    return str(x)


def report_lines(key, r):
    if r["status"]=="unavailable":
        return [("No usable sourced dataset or rows supplied. "+r["limitation"],r["source_ids"])]
    out=[("Basis: "+r["basis"]+"; currency "+r["currency"]+"; sector "+r["sector"]+"; observations "+str(r["first_date"])+" to "+str(r["last_date"])+". "+r["basis_note"],r["source_ids"])]
    if key=="valuation_history":
        for name,row in r.get("summary",{}).items():
            out.append((name+": "+format_value(row),r["source_ids"]))
    else:
        rows=r["rows"] if key in ("factor_analysis","monte_carlo") else r["rows"][-5:]
        for row in rows:
            text="; ".join(k.replace("_"," ")+": "+format_value(v) for k,v in row.items() if k!="source_ids")
            out.append((text,row.get("source_ids",r["source_ids"])))
        if len(rows)<len(r["rows"]):
            out.append(("Showing latest five annual rows; full history in derived advanced-analysis.json.",[]))
    out.append(("Ratios and percentiles are decimals unless explicitly stated. "+r["limitation"],[]))
    return out
