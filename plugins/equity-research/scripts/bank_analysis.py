"""Bank-specific profitability, regulatory capital, asset quality and liquidity."""
from advanced_common import inputs, output, ratio, diff, finite

FIELDS={k:"nonnegative" for k in ("average_earning_assets","average_tangible_common_equity","average_assets","noninterest_expense","loans","nonperforming_loans","allowance","average_loans","cet1_capital","risk_weighted_assets","deposits","market_cap","tangible_common_equity","liquid_assets","net_30d_outflows")}
FIELDS.update({"net_chargeoffs":"signed","net_interest_income":"signed","noninterest_income":"signed","net_income_common":"signed","net_income":"signed","cet1_required":"rate","nsfr":"nonnegative"})


def calculate(d):
    x=inputs(d,"bank",FIELDS,("FY",),("bank",))
    rows=[]
    for r in x["rows"] if x else []:
        g=r.get
        from advanced_common import total
        cet1=ratio(g("cet1_capital"),g("risk_weighted_assets"))
        if finite(g("loans")) and finite(g("nonperforming_loans")) and g("nonperforming_loans")>g("loans"):
            raise ValueError("nonperforming loans exceed total loans")
        rows.append({"date":r["date"],"nim":ratio(g("net_interest_income"),g("average_earning_assets")),
                     "rotce":ratio(g("net_income_common"),g("average_tangible_common_equity")),"roa":ratio(g("net_income"),g("average_assets")),
                     "efficiency_ratio":ratio(g("noninterest_expense"),total(g("net_interest_income"),g("noninterest_income"))),
                     "npl_ratio":ratio(g("nonperforming_loans"),g("loans")),"allowance_npl_coverage":ratio(g("allowance"),g("nonperforming_loans")),
                     "net_chargeoff_ratio":ratio(g("net_chargeoffs"),g("average_loans")),"cet1":cet1,"cet1_buffer":diff(cet1,g("cet1_required")),
                     "loan_deposit_ratio":ratio(g("loans"),g("deposits")),"lcr":ratio(g("liquid_assets"),g("net_30d_outflows")),"nsfr":g("nsfr"),
                     "price_tangible_book":ratio(g("market_cap"),g("tangible_common_equity")),"source_ids":r["source_ids"]})
    return output(x,rows,"Use regulatory definitions and jurisdiction-specific required CET1 including applicable buffers; LCR requires eligible HQLA and net stressed outflows. Ratios are not solvency certification. Price/tangible book is a retrospective fiscal-end metric, not a point-in-time trading signal. Use existing sector residual-income/DDM valuation separately.")
