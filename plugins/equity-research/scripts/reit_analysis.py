"""REIT operating and distribution metrics on explicitly reconciled accounting basis."""
from advanced_common import inputs, output, ratio, total, diff, finite, growth, adjacent

FIELDS={k:"signed" for k in ("net_income","property_sale_gain","ffo_other_adjustments","affo_adjustments","reported_affo","same_store_noi","ebitda_re")}
FIELDS.update({k:"nonnegative" for k in ("real_estate_da","impairment_adjustments","maintenance_capex","distributions","units","debt","cash","gross_asset_value","interest_expense","market_cap","nav_equity","weighted_average_lease_years")})
FIELDS["occupancy"]="rate"


def calculate(d):
    x=inputs(d,"reit",FIELDS,("FY",),("reit",))
    rows=[]
    prev=None
    for r in x["rows"] if x else []:
        g=r.get
        ffo=total(g("net_income"),g("real_estate_da"),diff(0,g("property_sale_gain")),g("impairment_adjustments"),g("ffo_other_adjustments"))
        affo=total(ffo,diff(0,g("maintenance_capex")),g("affo_adjustments"))
        reported=g("reported_affo")
        if finite(affo) and finite(reported) and abs(affo-reported)>max(1e-6,abs(reported)*.01):
            raise ValueError("AFFO bridge does not reconcile with reported AFFO")
        nd=diff(g("debt"),g("cash"))
        p=prev if prev and adjacent(prev,r) else {}
        rows.append({"date":r["date"],"ffo":ffo,"reconciled_affo":affo,"reported_affo":reported,"affo_per_unit":ratio(affo,g("units")),
                     "dpu":ratio(g("distributions"),g("units")),"affo_payout":ratio(g("distributions"),affo),"occupancy":g("occupancy"),
                     "same_store_noi_growth":growth(g("same_store_noi"),p.get("same_store_noi")),"weighted_average_lease_years":g("weighted_average_lease_years"),
                     "net_debt_ebitdare":ratio(nd,g("ebitda_re")),"debt_gross_assets":ratio(g("debt"),g("gross_asset_value")),
                     "interest_coverage":ratio(g("ebitda_re"),g("interest_expense")),"p_affo":ratio(g("market_cap"),affo),"p_nav":ratio(g("market_cap"),g("nav_equity")),
                     "source_ids":sorted(set(r["source_ids"]+p.get("source_ids",[])))})
        prev=r
    return output(x,rows,"FFO/AFFO adjustments must reconcile issuer and jurisdiction methodology; AFFO is nonstandard and not inferred from CFO. DPU uses matched common units; leverage definitions and appraisals need review. Fiscal-end P/AFFO and P/NAV are retrospective; use existing sector NAV/AFFO valuation separately.")
