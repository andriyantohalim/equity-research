"""Run-rate restructuring scenarios; never infer undisclosed payroll costs."""
from transaction_analysis import metric


def calculate(event):
    if event["status"] not in ("announced","approved","completed"):
        return {}
    kind=event["kind"]
    def m(names, fn):
        return metric(event,names,fn,names)
    if kind in ("restructuring","layoffs","closure"):
        gross=("employees_affected","annual_cost_per_employee")
        net=gross+("annual_offset_costs",)
        return {
            "gross_annual_workforce_savings":m(gross,lambda a,b:a*b),
            "net_annual_workforce_savings":m(net,lambda a,b,c:a*b-c),
            "first_year_net_benefit":m(net+("one_time_cash_cost","first_year_realization_fraction"),lambda a,b,c,d,f:(a*b-c)*f-d if f<=1 else None),
            "simple_payback_years":m(net+("one_time_cash_cost",),lambda a,b,c,d:d/(a*b-c) if a*b-c>0 else None),
            "net_annual_disclosed_savings":m(("annual_disclosed_savings","annual_offset_costs"),lambda a,b:a-b),
        }
    if kind=="expansion":
        return {"annual_incremental_operating_profit":m(("annual_incremental_revenue","annual_incremental_operating_cost"),lambda a,b:a-b),
                "simple_operating_return_on_capex":m(("annual_incremental_revenue","annual_incremental_operating_cost","capital_expenditure"),lambda a,b,c:(a-b)/c if c>0 else None)}
    if kind=="financing":
        return {"annual_interest_cost_change":m(("new_debt_principal","new_interest_rate","retired_debt_principal","retired_interest_rate"),lambda a,b,c,d:a*b-c*d)}
    if kind=="contract":
        return {"average_annual_contract_ceiling":m(("contract_ceiling","contract_years"),lambda a,b:a/b if b>0 else None)}
    return {}
