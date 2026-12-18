"""Cash deployment and financing bridge for nonfinancial operating issuers."""
from advanced_common import inputs, output, ratio, total, diff

FIELDS={k:"nonnegative" for k in ("capex","acquisitions","dividends","repurchases","issuance","debt_issued","debt_repaid","research_expense")}
FIELDS.update({"cfo":"signed","revenue":"nonnegative"})


def calculate(d):
    x=inputs(d,"capital_allocation",FIELDS,("FY",),("operating",))
    rows=[]
    for r in x["rows"] if x else []:
        g=r.get
        fcf=diff(g("cfo"),g("capex"))
        net_buybacks=diff(g("repurchases"),g("issuance"))
        cash_returns=total(g("dividends"),g("repurchases"))
        net_debt=diff(g("debt_issued"),g("debt_repaid"))
        uses=total(g("capex"),g("acquisitions"),g("dividends"),g("repurchases"))
        rows.append({"date":r["date"],"fcf":fcf,"gross_cash_returns":cash_returns,"net_buybacks":net_buybacks,
                     "net_debt_raised":net_debt,"capital_uses":uses,"operating_cash_after_uses":diff(g("cfo"),uses),
                     "cash_returns_fcf":ratio(cash_returns,fcf),"capex_revenue":ratio(g("capex"),g("revenue")),
                     "research_expense_revenue":ratio(g("research_expense"),g("revenue")),"source_ids":r["source_ids"]})
    return output(x,rows,"Cash uses are a selected bridge, not a full cash-flow reconciliation. R&D is expensed and not added to cash uses. Financing and shortfall do not prove debt-funded distributions.")
