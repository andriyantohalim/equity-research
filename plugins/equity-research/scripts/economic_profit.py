"""Operating return on capital versus a sourced period-matched WACC assumption."""
from advanced_common import inputs, output, ratio, total, diff, product, finite, adjacent

FIELDS={"operating_income":"signed","tax_rate":"rate","wacc":"rate","invested_capital":"signed"}


def calculate(d):
    x=inputs(d,"economic_profit",FIELDS,("FY",),("operating",))
    rows=[]
    prev=None
    for r in x["rows"] if x else []:
        g=r.get
        start=prev.get("invested_capital") if prev and adjacent(prev,r) else None
        end=g("invested_capital")
        combined=total(start,end)
        average=combined/2 if combined is not None and start>0 and end>0 else None
        tax=g("tax_rate")
        nopat=product(g("operating_income"),1-tax) if finite(tax) else None
        roic=ratio(nopat,average)
        wacc=g("wacc")
        if wacc is not None and not 0<wacc<1:
            raise ValueError("WACC must be between zero and one")
        charge=product(average,wacc)
        rows.append({"date":r["date"],"average_invested_capital":average,"nopat":nopat,"roic":roic,"wacc":wacc,
                     "roic_wacc_spread":diff(roic,wacc),"capital_charge":charge,"economic_profit":diff(nopat,charge),
                     "source_ids":sorted(set(r["source_ids"]+(prev["source_ids"] if prev and adjacent(prev,r) else [])))})
        prev=r
    return output(x,rows,"Use consistent adjusted invested capital, operating profit and tax basis; historical WACC is an assumption, not an observed fact. Economic profit is not accounting net income.")
