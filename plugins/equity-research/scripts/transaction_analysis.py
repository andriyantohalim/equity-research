"""Conditional transaction arithmetic; amounts in one currency and annual basis."""
from math import isfinite


def values(event, names, nonnegative=()):
    result = []
    missing = False
    for name in names:
        obs = event["observations"].get(name)
        if obs is None:
            missing = True
            continue
        v = obs["value"]
        if type(v) not in (int, float) or not isfinite(v) or (name in nonnegative and v < 0):
            raise ValueError("Invalid financial observation: " + name)
        result.append(v)
    return None if missing else result


def metric(event, names, fn, nonnegative=()):
    v = values(event, names, nonnegative)
    if v is None:
        return None
    n = fn(*v)
    if n is None:
        return None
    if not isfinite(n):
        raise ValueError("Nonfinite calculated metric")
    obs = [event["observations"][k] for k in names]
    return {"value": n, "input_metrics": list(names), "source_ids": sorted({s for o in obs for s in o["source_ids"]}), "basis": "scenario" if any(o["basis"] == "scenario" for o in obs) else "management_estimate" if any(o["basis"] == "management_estimate" for o in obs) else "calculated_from_reported"}


def calculate(event):
    if event["kind"] not in ("acquisition", "merger", "divestiture"):
        return {}
    if event["status"] not in ("announced", "approved", "completed"):
        return {}
    m = lambda names, fn, nonnegative=(): metric(event, names, fn, nonnegative)
    if event["kind"] == "divestiture":
        return {
            "net_sale_proceeds": m(("sale_proceeds", "transaction_costs", "cash_taxes"), lambda a,b,c:a-b-c, ("sale_proceeds","transaction_costs","cash_taxes")),
            "annual_revenue_change": m(("disposed_revenue",), lambda a:-a, ("disposed_revenue",)),
            "annual_ebitda_change": m(("disposed_ebitda", "stranded_costs", "recurring_savings"), lambda a,b,c:-a-b+c, ("stranded_costs","recurring_savings")),
            "pro_forma_net_debt": m(("buyer_net_debt", "sale_proceeds", "transaction_costs", "cash_taxes"), lambda d,a,b,c:d-a+b+c, ("sale_proceeds","transaction_costs","cash_taxes")),
        }
    revenue = ("buyer_revenue", "target_revenue")
    ebitda = ("buyer_ebitda", "target_ebitda", "annual_synergies", "recurring_integration_costs")
    debt = ("buyer_net_debt", "incremental_net_debt")
    income = ("buyer_net_income","target_net_income","after_tax_incremental_earnings","buyer_shares","new_shares")
    def eps(a,b,c,s,n):
        return (a+b+c)/(s+n)-a/s if s>0 and s+n>0 else None
    return {
        "pro_forma_revenue": m(revenue, lambda a,b:a+b, revenue),
        "pro_forma_ebitda": m(ebitda, lambda a,b,c,d:a+b+c-d, ebitda[2:]),
        "pro_forma_ebitda_margin": m(revenue+ebitda, lambda r,t,a,b,c,d:(a+b+c-d)/(r+t) if r+t>0 else None, revenue+ebitda[2:]),
        "pro_forma_net_debt": m(debt, lambda a,b:a+b),
        "pro_forma_net_leverage": m(debt+ebitda, lambda a,b,c,d,e,f:(a+b)/(c+d+e-f) if c+d+e-f>0 else None, ebitda[2:]),
        "purchase_enterprise_value_to_ebitda": m(("transaction_enterprise_value","target_ebitda"), lambda a,b:a/b if b>0 else None, ("transaction_enterprise_value",)),
        "eps_change": m(income, eps, ("buyer_shares","new_shares")),
        "estimated_goodwill": m(("consideration_fair_value","noncontrolling_interest_fair_value","previous_interest_fair_value","identifiable_net_assets_fair_value"), lambda a,b,c,d:a+b+c-d if a+b+c>=d else None, ("consideration_fair_value","noncontrolling_interest_fair_value","previous_interest_fair_value")),
        "offer_premium": m(("offer_price","unaffected_price"), lambda a,b:a/b-1 if b>0 else None, ("offer_price","unaffected_price")),
    }
